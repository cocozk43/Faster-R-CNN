"""auto_label.py — 用 YOLOv8 预训练模型自动标注犬类图
- 输入: raw_frames/<class>/*.jpg
- 输出: annotations/<class>/<basename>.xml  (Pascal VOC 格式)
- COCO 'dog' class id = 16
- 每个图的类别名从目录名推断（Husky / Dachshund / Corgi）
"""
import os
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.dom import minidom
from PIL import Image
from ultralytics import YOLO

# === 路径配置 ===
PROJECT = Path('/Users/ahs/Documents/文档/dog_detection_dataset')
RAW = PROJECT / 'raw_frames'
ANN = PROJECT / 'annotations'

CLASS_MAP = {
    'husky': 'Husky',
    'dachshund': 'Dachshund',
    'corgi': 'Corgi',
}

# === 模型加载 ===
# 优先用 yolov8m（更准），找不到就用 n（小但快）
model_paths = [
    Path('/Users/ahs/Documents/文档/yolov8m.pt'),
    Path.home() / 'yolov8m.pt',
    Path('/Users/ahs/Documents/文档/dog_detection_dataset/yolov8m.pt'),
    PROJECT.parent / '番茄叶片病害检测' / 'yolov8n.pt',  # 兜底
]
model = None
for mp in model_paths:
    if mp.exists():
        print(f'使用模型: {mp}')
        model = YOLO(str(mp))
        break
if model is None:
    print('下载 yolov8m.pt ...')
    model = YOLO('yolov8m.pt')

# === 自动标注 ===
total_imgs = 0
total_boxes = 0
no_detect = []

for cls_dir, class_name in CLASS_MAP.items():
    img_dir = RAW / cls_dir
    out_dir = ANN / cls_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    img_files = (sorted(img_dir.glob('*.jpg')) + sorted(img_dir.glob('*.png'))
                 + sorted(img_dir.glob('*.jpeg')) + sorted(img_dir.glob('*.JPG')))
    print(f'\n[{class_name}] {len(img_files)} 张图')

    for img_path in img_files:
        # 推理 (conf 越低漏检越少, 多余框 review 时删)
        results = model(str(img_path), verbose=False, conf=0.10, iou=0.45)
        r = results[0]

        # 拿 COCO 'dog' class (16) 的检测结果
        boxes_dog = []
        if r.boxes is not None:
            for box, cls in zip(r.boxes.xyxy, r.boxes.cls):
                if int(cls) == 16:  # COCO dog
                    x1, y1, x2, y2 = box.tolist()
                    boxes_dog.append((x1, y1, x2, y2))

        # 拿图片尺寸
        w, h = Image.open(img_path).size

        # 如果模型没检测到狗，留空标注（用户需要手动加）
        if not boxes_dog:
            no_detect.append(img_path.name)
            boxes_dog = []  # 空

        # 写 VOC XML
        xml_path = out_dir / f'{img_path.stem}.xml'
        root = ET.Element('annotation')
        ET.SubElement(root, 'folder').text = class_name
        ET.SubElement(root, 'filename').text = img_path.name
        size = ET.SubElement(root, 'size')
        ET.SubElement(size, 'width').text = str(w)
        ET.SubElement(size, 'height').text = str(h)
        ET.SubElement(size, 'depth').text = '3'

        for (x1, y1, x2, y2) in boxes_dog:
            obj = ET.SubElement(root, 'object')
            ET.SubElement(obj, 'name').text = class_name
            ET.SubElement(obj, 'pose').text = 'Unspecified'
            ET.SubElement(obj, 'truncated').text = '0'
            ET.SubElement(obj, 'difficult').text = '0'
            bndbox = ET.SubElement(obj, 'bndbox')
            # 限制在图像内
            ET.SubElement(bndbox, 'xmin').text = str(max(0, int(x1)))
            ET.SubElement(bndbox, 'ymin').text = str(max(0, int(y1)))
            ET.SubElement(bndbox, 'xmax').text = str(min(w, int(x2)))
            ET.SubElement(bndbox, 'ymax').text = str(min(h, int(y2)))

        # 美化输出
        rough = ET.tostring(root, encoding='utf-8')
        reparsed = minidom.parseString(rough)
        xml_path.write_bytes(reparsed.toprettyxml(indent='  ').encode('utf-8'))

        total_imgs += 1
        total_boxes += len(boxes_dog)

print(f'\n=== 总览 ===')
print(f'  标注图: {total_imgs} 张')
print(f'  标注框: {total_boxes} 个')
print(f'  未检测到狗: {len(no_detect)} 张')
if no_detect:
    print(f'  ⚠️  以下图模型没检测到狗，需要你手动加框:')
    for n in no_detect[:10]:
        print(f'    - {n}')
    if len(no_detect) > 10:
        print(f'    ... 还有 {len(no_detect)-10} 张')