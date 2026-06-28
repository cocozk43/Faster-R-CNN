# 基于 Faster R-CNN 的自构犬类品种检测 — 复现指南

完整代码 + 数据 + 模型 + 最终论文打包。已带数据，跳过 fetch 网络下载。

---

## 📦 资源清单

| 目录 | 大小 | 说明 |
|------|------|------|
| `code/` | 180 KB | 9 个 Python 脚本 |
| `data/` | 30 MB | 69 张图 + Pascal VOC 标注 + train/val 划分（已划分好） |
| `figures/` | 4.7 MB | 13 张论文插图（PNG） |
| `model/` | 158 MB | 训练好的 `best_model.pth`（state_dict）+ training_results.json |
| `yolo/` | 50 MB | yolov8m.pt（如果重新跑 auto_label 用，可选） |
| `paper/` | 4.6 MB | 最终 docx（参考用） |

**解压后总大小 ~250 MB**

---

## 🚀 三步跑通

### Step 1：装环境（5 分钟）

```bash
# Python 3.9+（3.10/3.11/3.12/3.13 都可以）
# 推荐 conda 环境，避免污染系统 Python
conda create -n dogdet python=3.11 -y
conda activate dogdet

# 装依赖（用国内镜像加速）
pip install torch torchvision -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install python-docx matplotlib ultralytics torchmetrics pycocotools lxml -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> ⚠️ Mac M1/M2/M3 用 CPU 或 MPS 都行。本代码强制 CPU（MPS 在 torchvision RPN 上会卡死）。
> 训练时长：CPU ~30 分钟（Apple M2），GPU ~5 分钟

### Step 2：验证环境（30 秒）

```bash
cd code
python -c "
import torch, torchvision, docx, matplotlib, ultralytics
print(f'torch={torch.__version__}')
print(f'torchvision={torchvision.__version__}')
print(f'python-docx={docx.__version__}')
print(f'matplotlib OK')
print(f'ultralytics OK')
"
```

应该看到 4 行版本号输出，无报错。

### Step 3：跑！三选一

---

## 🔁 模式 A：完整复现（推荐）— 走完整 pipeline

**总耗时：~35 分钟（CPU）**

```bash
cd code

# A1. 数据已经划分好，跳过 fetch/auto_label/split
# 直接看 data/ 目录：JPEGImages + Annotations + ImageSets/{train,val}.txt

# A2. （可选）验证数据集完整性
python train_faster_rcnn.py --check_only

# A3. 训练（需要 ~30 分钟）
python train_faster_rcnn.py

# A4. 生成 13 张论文插图
python gen_figures_v2.py --fig_dir ../figures --model ../model/best_model.pth
python gen_fig_fpn.py    --fig_dir ../figures --model ../model/best_model.pth

# A5. 重建 docx
python build_paper.py --fig_dir ../figures --out ../paper/基于Faster R-CNN的自构犬类品种检测研究.docx
```

> 路径说明：脚本默认从 `../figures` 读图、输出到 `../paper/`。可以传参数改。

---

## ⚡ 模式 B：跳过训练，只重建 docx（最快，2 分钟）

**前提：data/figures/ 都已就绪，不用重新训练**

```bash
cd code
python build_paper.py --fig_dir ../figures --out ../paper/基于Faster R-CNN的自构犬类品种检测研究.docx
```

只需要 `figures/`（13 张 PNG）+ `code/build_paper.py` + `code/omml_helpers.py`。

---

## 🔧 模式 C：完整从零（含数据下载 + 重新标注）

**如果 data/ 也是空的，需要从 Wikimedia 下载图像**

```bash
cd code

# C1. 下载原始图（需要外网，可能慢）
python fetch_dog_images_v2.py --out_dir ../data/raw
python fetch_dachshund_images.py --out_dir ../data/raw

# C2. 用 YOLOv8m 自动标注
python auto_label.py --yolo ../yolo/yolov8m.pt --raw ../data/raw --out ../data/labeled

# C3. 人工复核 + train/val 划分（必须手动！！！）
# 用 labelImg 等工具打开 ../data/labeled/ 确认所有框
python 3_split_dataset.py --labeled ../data/labeled --out ../data

# C4. 训练（30 分钟）
python train_faster_rcnn.py

# C5. 后续同模式 A 的 A4-A5
```

---

## 🐛 常见坑（先看再跑）

### 1. MPS 训练卡死
**症状**：第一次 forward 时 CPU 占用 0% 持续 90 秒无进展
**原因**：torchvision 的 RPN 在 Apple MPS 上有 bug
**修法**：`train_faster_rcnn.py` 里强制 `device = 'cpu'`，已写死

### 2. matplotlib 中文显示成方块
**症状**：图表里的中文变成 □□□
**修法**：
```python
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False
```
脚本里已经配好。如果还出问题，说明系统没装 Arial Unicode MS，用：
```bash
# Mac
brew install --cask font-noto-sans-cjk
# Linux
sudo apt install fonts-noto-cjk
```

### 3. CSDN 链接打不开
**症状**：论文里那 3 个蓝链点不开
**原因**：CSDN 对未登录用户的访问有限制
**修法**：复制链接到浏览器打开，或登录 CSDN 后再点

### 4. OMML 公式在 LibreOffice 里显示成方块
**症状**：公式 4-2、4-3 的 ∑ 部分显示成 □
**原因**：LibreOffice 的 m:nary 对 ∑ body 有渲染 bug
**修法**：用 Word 打开 docx（Word 2007+ 完整支持 OMML）；或用最新版的 LibreOffice（26.x 已修复大部分）

### 5. ultralytics 安装失败
**症状**：`pip install ultralytics` 报错
**修法**：
```bash
# 如果只是跑训练，不需要 ultralytics（只在 auto_label 阶段用）
# 跳过 C2 步骤即可
```

---

## 📁 项目结构

```
full_export/
├── code/                          ← 9 个 Python 脚本
│   ├── build_paper.py             ← 主入口
│   ├── omml_helpers.py            ← 公式生成器
│   ├── gen_figures_v2.py          ← 12 张图
│   ├── gen_fig_fpn.py             ← FPN 图
│   ├── fetch_dog_images_v2.py     ← 下载 Husky+Corgi
│   ├── fetch_dachshund_images.py  ← 下载 Dachshund
│   ├── auto_label.py              ← YOLOv8 自动标注
│   ├── 3_split_dataset.py         ← train/val 划分
│   └── train_faster_rcnn.py       ← Faster R-CNN 训练
├── data/                          ← Pascal VOC 格式
│   ├── JPEGImages/                ← 69 张原图
│   ├── Annotations/               ← 69 个 XML 标注
│   ├── ImageSets/Main/            ← train.txt + val.txt
│   ├── labels.txt                 ← 类别列表
│   ├── raw/{husky,dachshund,corgi}/  ← 原始下载
│   ├── train/{images,labels}/     ← 训练集
│   └── val/{images,labels}/       ← 验证集
├── figures/                       ← 13 张论文插图
├── model/                         ← 训练好的模型
├── yolo/                          ← yolov8m.pt
└── paper/                         ← 最终 docx
```

---

## 📊 关键数字（用于复现对比）

| 指标 | 值 |
|------|---|
| 训练样本 | 55 张 |
| 验证样本 | 14 张 |
| 训练时长 | 29.8 分钟（Apple M2 CPU） |
| 最优 mAP@0.5 | **55.9%** |
| 最优 mAP@0.5:0.95 | **28.9%** |
| 收敛 epoch | 6 |
| 类别召回 | Dachshund 2/8（最高），Husky 0/2，Corgi 0/5 |

---

## ❓ 不在资源里的东西

跑代码需要但**不在打包里**的：

1. **Wikimedia API key** — 仅 fetch_* 阶段需要，但模式 A/B 不需要（数据已下载）
2. **Network access** — 模式 A/B 不需要，模式 C 需要
3. **Mac / Linux** — 都行。Windows 没测过，可能要改路径分隔符

---

## 📞 出问题怎么排查

```bash
# 1. 看训练日志
cat ../model/training_results.json

# 2. 检查数据集完整性
ls ../data/JPEGImages | wc -l    # 应该 69
ls ../data/Annotations | wc -l    # 应该 69
cat ../data/ImageSets/Main/train.txt | wc -l   # 应该 55
cat ../data/ImageSets/Main/val.txt | wc -l     # 应该 14

# 3. 检查模型文件
ls -lh ../model/best_model.pth   # 应该 ~158 MB

# 4. 检查 Python 环境
python -c "import torch; print(torch.__version__)"
python -c "import torchvision; print(torchvision.__version__)"
```