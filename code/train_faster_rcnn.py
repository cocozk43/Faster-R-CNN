"""train_faster_rcnn.py — 直接 python 跑训练，不用 jupyter"""
import os, sys, time, json
import numpy as np
import torch
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import xml.etree.ElementTree as ET
from PIL import Image
import torchvision.transforms as T
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# === Config ===
import argparse
from pathlib import Path
_parser = argparse.ArgumentParser(description='Train Faster R-CNN on DogBreed-150')
_parser.add_argument('--data_root', default='../data',
                    help='Dataset root containing JPEGImages/Annotations/ImageSets (default: ../data)')
_parser.add_argument('--output_dir', default='../model',
                    help='Where to save best_model.pth + training curves (default: ../model)')
_parser.add_argument('--num_epochs', type=int, default=10)
_args = _parser.parse_args()

class Cfg:
    DATA_ROOT = _args.data_root
    NUM_CLASSES = 4   # 3 类 + 1 背景
    BATCH_SIZE = 2
    NUM_WORKERS = 0   # MPS 训练用 0 worker 更稳
    LR = 5e-4
    MOMENTUM = 0.9
    WEIGHT_DECAY = 5e-4
    NUM_EPOCHS = _args.num_epochs
    SEED = 42
    OUTPUT_DIR = _args.output_dir

cfg = Cfg()
os.makedirs(cfg.OUTPUT_DIR, exist_ok=True)
torch.manual_seed(cfg.SEED)
np.random.seed(cfg.SEED)

DOG_CLASSES = ['Husky', 'Dachshund', 'Corgi']

# === Dataset ===
def parse_voc_xml(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    boxes, labels = [], []
    for obj in root.findall('object'):
        label = obj.find('name').text
        bbox = obj.find('bndbox')
        x1 = float(bbox.find('xmin').text)
        y1 = float(bbox.find('ymin').text)
        x2 = float(bbox.find('xmax').text)
        y2 = float(bbox.find('ymax').text)
        boxes.append([x1, y1, x2, y2])
        labels.append(label)
    return boxes, labels

def load_split(txt_path):
    with open(txt_path) as f:
        return [line.strip() for line in f if line.strip()]

def collate_fn(batch):
    # torchvision Faster R-CNN 需要每个 target 至少 1 个 box
    # 过滤掉空标注 (auto-label 没检测到狗的图)
    filtered = [(img, t) for img, t in batch if len(t['boxes']) > 0]
    if not filtered:
        return None
    return tuple(zip(*filtered))

class DogDataset(Dataset):
    def __init__(self, root, image_set='train'):
        self.root = root
        self.ids = load_split(f'{root}/ImageSets/Main/{image_set}.txt')
        self.label_map = {c: i+1 for i, c in enumerate(DOG_CLASSES)}
        self.transform = T.Compose([T.ToTensor()])

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, idx):
        img_id = self.ids[idx]
        img = Image.open(f'{self.root}/JPEGImages/{img_id}.jpg').convert('RGB')
        boxes, labels = parse_voc_xml(f'{self.root}/Annotations/{img_id}.xml')
        boxes_t = torch.tensor(boxes, dtype=torch.float32)
        labels_t = torch.tensor([self.label_map[l] for l in labels], dtype=torch.int64)
        target = {'boxes': boxes_t, 'labels': labels_t}
        img_t = self.transform(img)
        return img_t, target

# === Train / Val ===
train_ds = DogDataset(cfg.DATA_ROOT, 'train')
val_ds   = DogDataset(cfg.DATA_ROOT, 'val')
train_loader = DataLoader(train_ds, batch_size=cfg.BATCH_SIZE, shuffle=True,
                          num_workers=cfg.NUM_WORKERS, collate_fn=collate_fn)
val_loader   = DataLoader(val_ds, batch_size=1, shuffle=False,
                          num_workers=cfg.NUM_WORKERS, collate_fn=collate_fn)
print(f'Train: {len(train_ds)} | Val: {len(val_ds)}')
print(f'Train batches: {len(train_loader)} | Val batches: {len(val_loader)}')

# === Model: torchvision Faster R-CNN (ResNet50 FPN) ===
from torchvision.models.detection import fasterrcnn_resnet50_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

model = fasterrcnn_resnet50_fpn(weights='DEFAULT')
in_features = model.roi_heads.box_predictor.cls_score.in_features
model.roi_heads.box_predictor = FastRCNNPredictor(in_features, cfg.NUM_CLASSES)

device = torch.device('cpu')  # MPS 太慢，CPU 更稳
# 改用环境变量控制: CUDA_VISIBLE_DEVICES=空 或 TORCH_DEVICE=cpu
import os as _os
_chosen = _os.environ.get('TORCH_DEVICE', 'cpu').lower()
if _chosen in ('mps', 'gpu', 'cuda'):
    try:
        device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    except Exception:
        device = torch.device('cpu')
model.to(device)
print(f'Device: {device}')

params = [p for p in model.parameters() if p.requires_grad]
optimizer = optim.SGD(params, lr=cfg.LR, momentum=cfg.MOMENTUM, weight_decay=cfg.WEIGHT_DECAY)
lr_scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)

# === Training loop ===
train_losses = {'total': [], 'rpn_obj': [], 'rpn_reg': [], 'roi_cls': [], 'roi_reg': []}
val_maps = {'map_50': [], 'map_50_95': []}

print(f'\n{"="*60}')
print(f'开始训练 | Epochs: {cfg.NUM_EPOCHS} | LR: {cfg.LR}')
print(f'{"="*60}\n')

best_map = 0.0
total_start = time.time()

for epoch in range(1, cfg.NUM_EPOCHS + 1):
    model.train()
    epoch_losses = {'total': [], 'loss_classifier': [], 'loss_box_reg': [],
                    'loss_objectness': [], 'loss_rpn_box_reg': []}
    epoch_start = time.time()

    for batch_idx, batch in enumerate(train_loader):
        if batch is None:
            continue
        images, targets = batch
        images = [img.to(device) for img in images]
        targets = [{k: v.to(device) for k, v in t.items()} for t in targets]

        loss_dict = model(images, targets)
        losses = sum(loss for loss in loss_dict.values())

        optimizer.zero_grad()
        losses.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        epoch_losses['total'].append(losses.item())
        for k, v in loss_dict.items():
            epoch_losses[k].append(v.item())

    lr_scheduler.step()
    avg = {k: float(np.mean(v)) if v else 0 for k, v in epoch_losses.items()}
    train_losses['total'].append(avg['total'])
    train_losses['rpn_obj'].append(avg['loss_objectness'])
    train_losses['rpn_reg'].append(avg['loss_rpn_box_reg'])
    train_losses['roi_cls'].append(avg['loss_classifier'])
    train_losses['roi_reg'].append(avg['loss_box_reg'])

    # === Eval ===
    model.eval()
    map_50, map_50_95 = 0.0, 0.0
    if len(val_loader) > 0:
        try:
            from torchmetrics.detection.mean_ap import MeanAveragePrecision
            metric = MeanAveragePrecision(box_format='xyxy')
            with torch.no_grad():
                for batch in val_loader:
                    if batch is None:
                        continue
                    images, targets = batch
                    images = [img.to(device) for img in images]
                    outputs = model(images)
                    metric.update(
                        [{k: v.cpu() for k, v in out.items()} for out in outputs],
                        targets,
                    )
            res = metric.compute()
            map_50 = float(res['map_50'])
            map_50_95 = float(res['map'])
        except Exception as e:
            print(f'  [eval err] {e}')
    val_maps['map_50'].append(map_50)
    val_maps['map_50_95'].append(map_50_95)

    elapsed = time.time() - epoch_start
    print(f'Epoch {epoch:2d}/{cfg.NUM_EPOCHS} | '
          f'Total: {avg["total"]:.3f} | RPN obj: {avg["loss_objectness"]:.3f} | '
          f'RPN reg: {avg["loss_rpn_box_reg"]:.3f} | '
          f'RoI cls: {avg["loss_classifier"]:.3f} | RoI reg: {avg["loss_box_reg"]:.3f} | '
          f'mAP@.5: {map_50*100:.1f}% | mAP@.5:.95: {map_50_95*100:.1f}% | '
          f'{elapsed:.0f}s')

    if map_50 > best_map:
        best_map = map_50
        torch.save(model.state_dict(), f'{cfg.OUTPUT_DIR}/best_model.pth')

total_time = time.time() - total_start
print(f'\n训练完成 | 总用时 {total_time/60:.1f} min | Best mAP@0.5: {best_map*100:.1f}%')

# === Save results ===
results = {
    'config': {k: v for k, v in vars(cfg).items() if not k.startswith('_')},
    'classes': DOG_CLASSES,
    'train_losses': train_losses,
    'val_maps': val_maps,
    'best_map_50': best_map,
    'total_time_min': total_time / 60,
    'device': str(device),
}
with open(f'{cfg.OUTPUT_DIR}/training_results.json', 'w') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# === Plot loss & mAP ===
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
epochs = range(1, cfg.NUM_EPOCHS + 1)
ax[0].plot(epochs, train_losses['total'], 'b-o', linewidth=2)
ax[0].set_title('Total Training Loss', fontsize=13, fontweight='bold')
ax[0].set_xlabel('Epoch'); ax[0].set_ylabel('Loss')
ax[0].grid(True, alpha=0.3)

ax[1].plot(epochs, [m*100 for m in val_maps['map_50']], 'r-o',
           label='mAP@0.5', linewidth=2)
ax[1].plot(epochs, [m*100 for m in val_maps['map_50_95']], 'b--s',
           label='mAP@0.5:0.95', linewidth=2)
ax[1].set_title('Validation mAP', fontsize=13, fontweight='bold')
ax[1].set_xlabel('Epoch'); ax[1].set_ylabel('mAP (%)')
ax[1].legend(); ax[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f'{cfg.OUTPUT_DIR}/training_curves.png', dpi=150, bbox_inches='tight')
print(f'✅ 训练曲线已保存: {cfg.OUTPUT_DIR}/training_curves.png')
print(f'✅ 训练结果 JSON: {cfg.OUTPUT_DIR}/training_results.json')