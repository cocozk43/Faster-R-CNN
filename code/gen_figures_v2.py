"""
Generate all 12 paper figures with a unified modern style.
v2: 升级配色 + 修版式 + 修 CJK 渲染
"""
import os
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.lines import Line2D
import matplotlib.font_manager as fm
from PIL import Image, ImageDraw, ImageFont

# ====== 全局配置 ======
import argparse
_parser = argparse.ArgumentParser(description='Generate the 12 main figures for the dog-breed Faster R-CNN paper')
_parser.add_argument('--fig_dir', default='../figures',
                    help='Directory to write figure PNGs (default: ../figures)')
_parser.add_argument('--model', default='../model/best_model.pth',
                    help='Trained model state_dict path (default: ../model/best_model.pth)')
_parser.add_argument('--data_root', default='../data',
                    help='Dataset root (default: ../data)')
_args = _parser.parse_args()

ROOT = Path('/Users/ahs/Documents/文档/dog_detection_dataset')
FIG_DIR = Path(_args.fig_dir).resolve()
FIG_DIR.mkdir(parents=True, exist_ok=True)
print(f'[gen_figures_v2] Writing figures to: {FIG_DIR}')

# 字体：跨平台 fallback — Mac / Windows / Linux 都有中文字体可选
import matplotlib.font_manager as fm
_available = {f.name for f in fm.fontManager.ttflist}
_FONT_CANDIDATES = [
    'Arial Unicode MS',       # macOS
    'PingFang SC',            # macOS
    'Microsoft YaHei',        # Windows
    'SimHei',                 # Windows (old)
    'Noto Sans CJK SC',       # Linux / cross-platform
    'Noto Sans CJK',          # Linux generic
    'WenQuanYi Zen Hei',      # Linux
    'Source Han Sans SC',     # cross-platform
    'DejaVu Sans',            # matplotlib default fallback (always available)
]
_PICKED = [name for name in _FONT_CANDIDATES if name in _available]
if not _PICKED:
    _PICKED = ['DejaVu Sans']
print(f'[font] Using CJK font: {_PICKED[0]} (candidates found: {_PICKED})')
plt.rcParams['font.sans-serif'] = _PICKED + ['DejaVu Sans']
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False

# 现代配色
COLORS = {
    'husky':    '#2563eb',  # blue
    'dachshund':'#f59e0b',  # amber
    'corgi':    '#10b981',  # green
    'text':     '#1f2937',
    'sub':      '#6b7280',
    'grid':     '#e5e7eb',
    'bg':       '#f9fafb',
    'primary':  '#4f46e5',  # indigo
    'warn':     '#ef4444',  # red
    'neutral':  '#94a3b8',  # slate
}
CLASS_COLORS = [COLORS['husky'], COLORS['dachshund'], COLORS['corgi']]
CLASS_NAMES = ['Husky', 'Dachshund', 'Corgi']

# 全局风格
plt.rcParams.update({
    'figure.dpi': 110,
    'savefig.dpi': 160,
    'savefig.bbox': 'tight',
    'savefig.facecolor': 'white',
    'axes.edgecolor': COLORS['sub'],
    'axes.labelcolor': COLORS['text'],
    'axes.titlesize': 14,
    'axes.titleweight': 'bold',
    'axes.titlecolor': COLORS['text'],
    'axes.labelsize': 11,
    'axes.linewidth': 1.0,
    'xtick.color': COLORS['text'],
    'ytick.color': COLORS['text'],
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'legend.frameon': False,
    'grid.color': COLORS['grid'],
    'grid.linewidth': 0.8,
})

# ====== 工具函数 ======
def setup_clean_axes(ax, hide_top_right=True):
    if hide_top_right:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(COLORS['sub'])
    ax.spines['bottom'].set_color(COLORS['sub'])
    ax.tick_params(colors=COLORS['text'])

def soft_grid(ax):
    ax.yaxis.grid(True, alpha=0.5, color=COLORS['grid'], linestyle='--', linewidth=0.7)
    ax.xaxis.grid(False)
    ax.set_axisbelow(True)

def draw_rounded_box(ax, x, y, w, h, text, fc='#ffffff', ec=COLORS['primary'],
                     text_color=COLORS['text'], fontsize=10, fontweight='normal',
                     radius=0.06, alpha=1.0, lw=1.5):
    """画一个圆角矩形 + 居中文字"""
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle=f"round,pad=0.02,rounding_size={radius}",
                         linewidth=lw, edgecolor=ec, facecolor=fc, alpha=alpha)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, text,
            ha='center', va='center',
            fontsize=fontsize, fontweight=fontweight,
            color=text_color, linespacing=1.3)

def draw_arrow(ax, p1, p2, color=COLORS['text'], lw=1.6, style='->', mutation=18):
    arrow = FancyArrowPatch(p1, p2, arrowstyle=style,
                            mutation_scale=mutation,
                            color=color, lw=lw,
                            shrinkA=4, shrinkB=4)
    ax.add_patch(arrow)

# ===================== 图 1: Faster R-CNN 架构 =====================
def fig1_architecture():
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 13)
    ax.set_aspect('equal')
    ax.axis('off')

    # 标题
    ax.text(11, 12.4, 'Faster R-CNN 双阶段检测器整体架构',
            ha='center', va='center', fontsize=15, fontweight='bold', color=COLORS['text'])
    ax.text(11, 11.7, 'Two-Stage Detector · ResNet-50 + FPN Backbone',
            ha='center', va='center', fontsize=10, color=COLORS['sub'], style='italic')

    # 第一行：Input → Backbone → FPN → Feature Map
    y1 = 9.0
    draw_rounded_box(ax, 0.3, y1, 2.6, 1.6, '输入图像\nInput Image',
                     fc='#f1f5f9', ec=COLORS['neutral'], text_color=COLORS['text'],
                     fontsize=10)
    draw_rounded_box(ax, 3.7, y1, 3.4, 1.6, 'ResNet-50\nBackbone',
                     fc=COLORS['primary'], ec=COLORS['primary'],
                     text_color='white', fontsize=11, fontweight='bold')
    draw_rounded_box(ax, 8.0, y1, 2.6, 1.6, 'FPN\n(特征金字塔)',
                     fc=COLORS['primary'], ec=COLORS['primary'],
                     text_color='white', fontsize=11, fontweight='bold')
    draw_rounded_box(ax, 11.5, y1, 2.6, 1.6, '共享特征图\nFeature Map',
                     fc=COLORS['dachshund'], ec=COLORS['dachshund'],
                     text_color='white', fontsize=11, fontweight='bold')

    # 第二行：RPN → Region Proposals → RoI Align
    y2 = 5.5
    draw_rounded_box(ax, 11.5, y2, 2.6, 1.6, 'RPN\n候选区域网络',
                     fc=COLORS['husky'], ec=COLORS['husky'],
                     text_color='white', fontsize=11, fontweight='bold')
    draw_rounded_box(ax, 8.0, y2, 2.6, 1.6, '候选区域\n~2000 个',
                     fc=COLORS['corgi'], ec=COLORS['corgi'],
                     text_color='white', fontsize=11, fontweight='bold')
    draw_rounded_box(ax, 4.5, y2, 2.6, 1.6, 'RoI Align\n统一尺寸',
                     fc=COLORS['corgi'], ec=COLORS['corgi'],
                     text_color='white', fontsize=11, fontweight='bold')

    # 第三行：RoI Features → 分类 + 回归
    y3 = 2.2
    # 中心 RoI 特征，加宽到 3.4，文本单行
    draw_rounded_box(ax, 4.4, y3, 3.4, 1.6, 'RoI 特征',
                     fc=COLORS['dachshund'], ec=COLORS['dachshund'],
                     text_color='white', fontsize=13, fontweight='bold')
    # 左侧分类器
    draw_rounded_box(ax, 0.3, y3, 2.6, 1.6, '分类器\n3 类 + 背景',
                     fc='#fef3c7', ec=COLORS['dachshund'],
                     text_color=COLORS['text'], fontsize=10, fontweight='bold')
    # 右侧边框回归器
    draw_rounded_box(ax, 9.1, y3, 2.6, 1.6, '边框回归器\nBBox Reg.',
                     fc='#fef3c7', ec=COLORS['dachshund'],
                     text_color=COLORS['text'], fontsize=10, fontweight='bold')

    # 底部输出
    draw_rounded_box(ax, 0.3, 0.2, 2.6, 1.0, '类别\nClass',
                     fc='white', ec=COLORS['neutral'], text_color=COLORS['text'],
                     fontsize=10)
    draw_rounded_box(ax, 9.1, 0.2, 2.6, 1.0, '检测框\nBBox',
                     fc='white', ec=COLORS['neutral'], text_color=COLORS['text'],
                     fontsize=10)

    # 箭头 - 第一行（横向）
    draw_arrow(ax, (2.9, 9.8), (3.7, 9.8), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (7.1, 9.8), (8.0, 9.8), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (10.6, 9.8), (11.5, 9.8), color=COLORS['sub'], lw=1.6)
    # FPN → RPN（向下右转）
    draw_arrow(ax, (12.8, 9.0), (12.8, 7.1), color=COLORS['sub'], lw=1.6)
    ax.text(13.4, 8.0, '共享', fontsize=8, color=COLORS['sub'], style='italic')
    # RPN → Region Proposals（向左）
    draw_arrow(ax, (11.5, 6.3), (10.6, 6.3), color=COLORS['sub'], lw=1.6)
    # Region Proposals → RoI Align（继续向左）
    draw_arrow(ax, (8.0, 6.3), (7.1, 6.3), color=COLORS['sub'], lw=1.6)
    # RoI Align → RoI Features（向下）
    draw_arrow(ax, (5.8, 5.5), (6.1, 3.8), color=COLORS['sub'], lw=1.6)
    # RoI Features → 分类 + 回归（直接左右分叉）
    draw_arrow(ax, (4.4, 3.0), (2.9, 3.0), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (7.8, 3.0), (9.1, 3.0), color=COLORS['sub'], lw=1.6)
    # 分类 → 类别
    draw_arrow(ax, (1.6, 2.2), (1.6, 1.2), color=COLORS['sub'], lw=1.6)
    # 回归 → BBox
    draw_arrow(ax, (10.4, 2.2), (10.4, 1.2), color=COLORS['sub'], lw=1.6)

    # 左侧标注 - Backbone 部分（共享权重）
    ax.annotate('', xy=(1.6, 4.0), xytext=(1.6, 9.5),
                arrowprops=dict(arrowstyle='-', color=COLORS['neutral'],
                                linestyle='--', lw=1.0))
    ax.text(0.15, 6.5, '共享\n权重', fontsize=9, color=COLORS['sub'],
            rotation=90, ha='center', va='center')

    # 图例
    legend_elements = [
        mpatches.Patch(facecolor=COLORS['primary'], edgecolor=COLORS['primary'],
                       label='特征提取 (Backbone + FPN)'),
        mpatches.Patch(facecolor=COLORS['husky'], edgecolor=COLORS['husky'],
                       label='候选框生成 (RPN)'),
        mpatches.Patch(facecolor=COLORS['corgi'], edgecolor=COLORS['corgi'],
                       label='区域池化 (RoI Align)'),
        mpatches.Patch(facecolor=COLORS['dachshund'], edgecolor=COLORS['dachshund'],
                       label='检测头 (Head)'),
    ]
    ax.legend(handles=legend_elements, loc='lower right', bbox_to_anchor=(0.99, 0.02),
              ncol=2, fontsize=9, frameon=True, framealpha=0.95,
              edgecolor=COLORS['grid'])

    plt.savefig(FIG_DIR / 'fig1_architecture.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig1_architecture.png')

# ===================== 图 2: RPN 内部结构 =====================
def fig2_rpn():
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 11)
    ax.set_aspect('equal')
    ax.axis('off')

    ax.text(12, 10.4, 'Region Proposal Network (RPN) 内部结构',
            ha='center', va='center', fontsize=15, fontweight='bold', color=COLORS['text'])
    ax.text(12, 9.7, '在每个特征图位置上生成 9 个 anchor，预测 前景/背景 + 边框偏移',
            ha='center', va='center', fontsize=10, color=COLORS['sub'], style='italic')

    # 左侧：输入 + 滑动窗口
    draw_rounded_box(ax, 0.5, 6.5, 3.0, 1.6, '特征图输入\nW × H × 256',
                     fc='#f1f5f9', ec=COLORS['neutral'], text_color=COLORS['text'],
                     fontsize=10, fontweight='bold')
    draw_rounded_box(ax, 4.5, 6.5, 3.0, 1.6, '3×3 滑动卷积\n共享中间层',
                     fc=COLORS['primary'], ec=COLORS['primary'],
                     text_color='white', fontsize=10, fontweight='bold')
    draw_arrow(ax, (3.5, 7.3), (4.5, 7.3), color=COLORS['sub'], lw=1.6)

    # 中间：分支
    draw_rounded_box(ax, 8.5, 8.0, 4.0, 1.5, 'cls 分支 (2k scores)\n9 anchors × 前景/背景',
                     fc=COLORS['husky'], ec=COLORS['husky'],
                     text_color='white', fontsize=10, fontweight='bold')
    draw_rounded_box(ax, 8.5, 5.0, 4.0, 1.5, 'reg 分支 (4k coords)\n9 anchors × (dx,dy,dw,dh)',
                     fc=COLORS['dachshund'], ec=COLORS['dachshund'],
                     text_color='white', fontsize=10, fontweight='bold')

    # 从 3×3 conv 分叉
    draw_arrow(ax, (7.5, 7.5), (8.5, 8.7), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (7.5, 7.0), (8.5, 5.7), color=COLORS['sub'], lw=1.6)

    # 右侧：anchors + proposals
    draw_rounded_box(ax, 13.5, 6.5, 4.0, 1.6, 'k=9 anchors\n3 尺度 × 3 长宽比',
                     fc='#fef3c7', ec=COLORS['dachshund'],
                     text_color=COLORS['text'], fontsize=10, fontweight='bold')
    draw_rounded_box(ax, 18.5, 6.5, 4.5, 1.6, '候选框 Proposals\n~2000 (NMS 后)',
                     fc=COLORS['corgi'], ec=COLORS['corgi'],
                     text_color='white', fontsize=10, fontweight='bold')

    draw_arrow(ax, (12.5, 8.7), (13.5, 7.7), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (12.5, 5.7), (13.5, 6.9), color=COLORS['sub'], lw=1.6)
    draw_arrow(ax, (17.5, 7.3), (18.5, 7.3), color=COLORS['sub'], lw=1.6)

    # 底部说明
    ax.text(12, 3.0, '每个 anchor 预测 2 类（前景 / 背景）+ 4 维坐标偏移 (dx, dy, dw, dh)',
            ha='center', va='center', fontsize=11, color=COLORS['text'],
            bbox=dict(boxstyle='round,pad=0.5', facecolor=COLORS['bg'],
                      edgecolor=COLORS['grid'], linewidth=1))
    ax.text(12, 1.5, '特征图上每个位置 → 9 个 anchor → 共 ~20k 候选 → NMS 后 ~2k 候选',
            ha='center', va='center', fontsize=10, color=COLORS['sub'], style='italic')

    plt.savefig(FIG_DIR / 'fig2_rpn.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig2_rpn.png')

# ===================== 图 3: 数据样本 3×3 网格 =====================
def fig3_data_samples():
    # 每类 3 张图，统一大小
    sample_map = {
        'Husky':     ['husky_001.jpg', 'husky_002.jpg', 'husky_003.jpg'],
        'Dachshund': ['dachshund_001.jpg', 'dachshund_004.jpg', 'dachshund_003.jpg'],
        'Corgi':     ['corgi_001.jpg', 'corgi_003.jpg', 'corgi_002.jpg'],
    }
    cls_dir_map = {
        'Husky': Path(_args.data_root) / 'raw' / 'husky',
        'Dachshund': Path(_args.data_root) / 'raw' / 'dachshund',
        'Corgi': Path(_args.data_root) / 'raw' / 'corgi',
    }

    fig, axes = plt.subplots(3, 3, figsize=(10, 11))
    fig.suptitle('自构犬类数据集样本示例 (三类各 3 张，共 9 张)',
                 fontsize=15, fontweight='bold', color=COLORS['text'], y=0.995)

    for row, cls in enumerate(CLASS_NAMES):
        for col, fname in enumerate(sample_map[cls]):
            ax = axes[row, col]
            img_path = cls_dir_map[cls] / fname
            if img_path.exists():
                img = Image.open(img_path)
                # 等比缩放到 240×240 减小文件
                img.thumbnail((240, 240), Image.LANCZOS)
                ax.imshow(img)
            else:
                ax.text(0.5, 0.5, 'N/A', ha='center', va='center', color=COLORS['sub'])
            ax.set_xticks([]); ax.set_yticks([])

            # 类别名 + 边框色
            color = CLASS_COLORS[row]
            for spine in ax.spines.values():
                spine.set_edgecolor(color)
                spine.set_linewidth(2.5)

            # 用 set_title 替代 ax.text，标题会自动水平居中
            ax.set_title(f'{cls} · {fname.split(".")[0]}',
                         fontsize=10, fontweight='bold', color=color, pad=6)

    # 行标签（左侧分类名）
    for row, cls in enumerate(CLASS_NAMES):
        fig.text(0.005, 0.78 - row * 0.265, cls,
                 fontsize=14, fontweight='bold', color=CLASS_COLORS[row],
                 rotation=90, ha='center', va='center')

    plt.tight_layout()
    plt.subplots_adjust(top=0.94, hspace=0.30, wspace=0.08, left=0.05, right=0.98)
    plt.savefig(FIG_DIR / 'fig3_data_samples.png', dpi=110, bbox_inches='tight',
                facecolor='white', pad_inches=0.1)
    plt.close()
    print('  ✓ fig3_data_samples.png')

# ===================== 图 4: 预处理流程 =====================
def fig4_preprocessing():
    fig, ax = plt.subplots(figsize=(13, 4.5))
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 9)
    ax.set_aspect('equal')
    ax.axis('off')

    ax.text(13, 8.4, '数据采集与标注流程',
            ha='center', va='center', fontsize=15, fontweight='bold', color=COLORS['text'])
    ax.text(13, 7.7, 'Wikimedia Commons + 开放图库 → 人工筛选 → 自动标注 → 人工复核',
            ha='center', va='center', fontsize=10, color=COLORS['sub'], style='italic')

    # 6 个步骤
    steps = [
        ('原始候选\n104 张',     'Wikimedia / 开放图库',  COLORS['neutral'], 'white'),
        ('人工筛选\n剔除噪声',  '剔除破碎 / 错类',     COLORS['primary'],  'white'),
        ('有效图像\n69 张',     '三类各 20-28 张',     COLORS['dachshund'],'white'),
        ('YOLOv8m\n自动标注',   'COCO 预训练',          COLORS['husky'],    'white'),
        ('人工复核\n修正框',     '校对 84 个框',         COLORS['corgi'],    'white'),
        ('VOC XML\n格式输出',   'PASCAL 格式',          COLORS['neutral'],  'white'),
    ]
    x_positions = [1.0, 5.2, 9.4, 13.6, 17.8, 22.0]
    y = 3.5
    box_w, box_h = 3.6, 2.0
    for i, ((title, sub, fc, tc), x) in enumerate(zip(steps, x_positions)):
        # 主框
        draw_rounded_box(ax, x, y, box_w, box_h, title,
                         fc=fc, ec=fc, text_color=tc, fontsize=11, fontweight='bold')
        # 下方说明
        ax.text(x + box_w/2, y - 0.7, sub, ha='center', va='center',
                fontsize=9, color=COLORS['sub'], style='italic')
        # 步骤编号
        ax.text(x, y + box_h + 0.5, f'Step {i+1}', ha='center', va='center',
                fontsize=9, color=COLORS['sub'], fontweight='bold')
        # 箭头
        if i < len(steps) - 1:
            draw_arrow(ax, (x + box_w, y + box_h/2),
                       (x_positions[i+1], y + box_h/2),
                       color=COLORS['sub'], lw=1.8)

    # 底部统计条
    ax.text(13, 0.4,
            '最终数据集：69 张 / 84 框  →  8:2 随机划分 (seed=42)  →  55 训练 + 14 验证',
            ha='center', va='center', fontsize=11, color=COLORS['text'],
            fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#fef3c7',
                      edgecolor=COLORS['dachshund'], linewidth=1.2))

    plt.savefig(FIG_DIR / 'fig4_preprocessing.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig4_preprocessing.png')

# ===================== 图 5: 类别分布 =====================
def fig5_class_distribution():
    # 训练 / 验证 / 总数
    data = {
        'Husky':     {'train': 18, 'val': 2, 'total': 20},
        'Dachshund': {'train': 21, 'val': 7, 'total': 28},
        'Corgi':     {'train': 16, 'val': 5, 'total': 21},
    }

    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(CLASS_NAMES))
    w = 0.27

    # 三组柱
    bars1 = ax.bar(x - w, [data[c]['train'] for c in CLASS_NAMES], w,
                   label='训练集', color=COLORS['primary'], edgecolor='white', linewidth=1.2)
    bars2 = ax.bar(x,     [data[c]['val'] for c in CLASS_NAMES], w,
                   label='验证集', color=COLORS['dachshund'], edgecolor='white', linewidth=1.2)
    bars3 = ax.bar(x + w, [data[c]['total'] for c in CLASS_NAMES], w,
                   label='合计', color=COLORS['neutral'], edgecolor='white', linewidth=1.2)

    # 数值标签
    for bars in [bars1, bars2, bars3]:
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width()/2, h + 0.5, f'{int(h)}',
                    ha='center', va='bottom', fontsize=10, fontweight='bold',
                    color=COLORS['text'])

    ax.set_xticks(x)
    ax.set_xticklabels(CLASS_NAMES, fontsize=12, fontweight='bold')
    ax.set_ylabel('样本数 (张)', fontsize=11, fontweight='bold')
    ax.set_title('自构数据集各类别训练/验证样本分布', fontsize=14, fontweight='bold', pad=12)
    ax.set_ylim(0, 35)
    ax.legend(loc='upper right', fontsize=10, ncol=3)
    soft_grid(ax)
    setup_clean_axes(ax)

    # 类别颜色
    for i, c in enumerate(CLASS_NAMES):
        ax.axvspan(i - 0.5, i + 0.5, alpha=0.05, color=CLASS_COLORS[i], zorder=0)

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig5_class_distribution.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig5_class_distribution.png')

# ===================== 图 6: 划分饼图 → Donut =====================
def fig6_split_pie():
    fig, ax = plt.subplots(figsize=(7, 6.5))

    sizes = [55, 14]
    labels = ['训练集\n55 张\n(80%)', '验证集\n14 张\n(20%)']
    colors = [COLORS['primary'], COLORS['dachshund']]
    explode = (0.03, 0.03)

    wedges, texts = ax.pie(sizes, labels=labels, colors=colors,
                            explode=explode, startangle=90,
                            wedgeprops=dict(width=0.45, edgecolor='white', linewidth=3),
                            textprops={'fontsize': 12, 'fontweight': 'bold',
                                       'color': COLORS['text']},
                            labeldistance=1.12)

    # 中心文字
    ax.text(0, 0.08, '69', ha='center', va='center',
            fontsize=42, fontweight='bold', color=COLORS['text'])
    ax.text(0, -0.18, '总样本数', ha='center', va='center',
            fontsize=11, color=COLORS['sub'])

    ax.set_title('数据集 8:2 随机划分  (随机种子 42)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_aspect('equal')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig6_split_pie.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig6_split_pie.png')

# ===================== 图 7: 训练曲线 =====================
def fig7_training_curves():
    with open(Path(_args.data_root).parent / 'model' / 'training_results.json') as f:
        results = json.load(f)

    total = results['train_losses']['total']
    map_50 = [v * 100 for v in results['val_maps']['map_50']]
    map_50_95 = [v * 100 for v in results['val_maps']['map_50_95']]
    epochs = list(range(1, len(total) + 1))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    # 左：总损失
    ax1.plot(epochs, total, marker='o', markersize=9, linewidth=2.5,
             color=COLORS['primary'], markerfacecolor='white',
             markeredgewidth=2.5, markeredgecolor=COLORS['primary'])
    for x, y in zip(epochs, total):
        ax1.annotate(f'{y:.3f}', (x, y), textcoords='offset points',
                     xytext=(0, 12), ha='center', fontsize=9,
                     color=COLORS['text'], fontweight='bold')
    ax1.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Loss', fontsize=12, fontweight='bold')
    ax1.set_title('训练总损失 (Total Loss)', fontsize=14, fontweight='bold', pad=12)
    ax1.set_xticks(epochs)
    ax1.set_ylim(0, max(total) * 1.15)
    soft_grid(ax1)
    setup_clean_axes(ax1)

    # 右：mAP
    ax2.plot(epochs, map_50, marker='o', markersize=9, linewidth=2.5,
             label='mAP@0.5', color=COLORS['warn'],
             markerfacecolor='white', markeredgewidth=2.5, markeredgecolor=COLORS['warn'])
    ax2.plot(epochs, map_50_95, marker='s', markersize=9, linewidth=2.5,
             label='mAP@0.5:0.95', color=COLORS['primary'], linestyle='--',
             markerfacecolor='white', markeredgewidth=2.5, markeredgecolor=COLORS['primary'])

    for x, y in zip(epochs, map_50):
        ax2.annotate(f'{y:.1f}', (x, y), textcoords='offset points',
                     xytext=(0, 12), ha='center', fontsize=9,
                     color=COLORS['warn'], fontweight='bold')
    for x, y in zip(epochs, map_50_95):
        ax2.annotate(f'{y:.1f}', (x, y), textcoords='offset points',
                     xytext=(0, -16), ha='center', fontsize=9,
                     color=COLORS['primary'], fontweight='bold')

    ax2.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax2.set_ylabel('mAP (%)', fontsize=12, fontweight='bold')
    ax2.set_title('验证集 mAP 曲线', fontsize=14, fontweight='bold', pad=12)
    ax2.set_xticks(epochs)
    ax2.set_ylim(0, 70)
    ax2.legend(loc='lower right', fontsize=11)
    soft_grid(ax2)
    setup_clean_axes(ax2)

    # 标注最佳
    best_idx = map_50.index(max(map_50))
    ax2.scatter([epochs[best_idx]], [map_50[best_idx]],
                s=300, facecolor='none', edgecolor=COLORS['warn'],
                linewidth=2, zorder=5)
    ax2.annotate(f'最佳: {map_50[best_idx]:.1f}%',
                 xy=(epochs[best_idx], map_50[best_idx]),
                 xytext=(epochs[best_idx] + 0.5, map_50[best_idx] + 8),
                 fontsize=10, color=COLORS['warn'], fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=COLORS['warn'], lw=1.2))

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig7_training_curves.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig7_training_curves.png')

# ===================== 图 8: 损失分项 =====================
def fig8_loss_components():
    with open(Path(_args.data_root).parent / 'model' / 'training_results.json') as f:
        results = json.load(f)

    losses = results['train_losses']
    epochs = list(range(1, 11))

    fig, ax = plt.subplots(figsize=(11, 5.5))

    components = [
        ('rpn_obj',    'RPN objectness',   COLORS['corgi'],    'o'),
        ('rpn_reg',    'RPN box regression', COLORS['husky'],  's'),
        ('roi_cls',    'RoI classifier',   COLORS['warn'],     '^'),
        ('roi_reg',    'RoI box regression', COLORS['primary'], 'D'),
    ]
    for key, label, color, marker in components:
        ax.plot(epochs, losses[key], marker=marker, markersize=8, linewidth=2.2,
                label=label, color=color, markerfacecolor='white',
                markeredgewidth=2, markeredgecolor=color)

    ax.set_xlabel('Epoch', fontsize=12, fontweight='bold')
    ax.set_ylabel('Loss', fontsize=12, fontweight='bold')
    ax.set_title('训练过程各分项损失曲线', fontsize=14, fontweight='bold', pad=12)
    ax.set_xticks(epochs)
    ax.set_ylim(0, 1.3)
    ax.legend(loc='upper right', fontsize=10, ncol=2)
    soft_grid(ax)
    setup_clean_axes(ax)

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig8_loss_components.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig8_loss_components.png')

# ===================== 图 9: 检测结果可视化 =====================
def fig9_detection_results():
    """每类挑 1 张 val 图，3 类 × (预测 | GT) = 3×2"""
    # 从 val.txt 挑 1 张/类
    val_imgs = {
        'Husky':     'husky_husky_002',
        'Dachshund': 'dachshund_dachshund_004',
        'Corgi':     'corgi_corgi_008',
    }
    cls_color = {
        'Husky': COLORS['husky'],
        'Dachshund': COLORS['dachshund'],
        'Corgi': COLORS['corgi'],
    }

    val_dir = Path(_args.data_root) / 'JPEGImages'

    fig, axes = plt.subplots(3, 2, figsize=(11, 13))
    fig.suptitle('验证集检测结果可视化（左：模型预测 | 右：真实标签）',
                 fontsize=15, fontweight='bold', color=COLORS['text'], y=0.995)

    # 训练好的模型来预测
    try:
        from torchvision.models.detection import fasterrcnn_resnet50_fpn
        from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
        import torch
        from torchvision import transforms as T
        device = 'cpu'

        model = fasterrcnn_resnet50_fpn(weights=None)
        in_features = model.roi_heads.box_predictor.cls_score.in_features
        model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes=4)
        ckpt = torch.load(Path(_args.model).resolve(),
                          map_location=device, weights_only=False)
        # checkpoint 可能是 state_dict 或 dict(state_dict=..., ...)
        if isinstance(ckpt, dict) and 'model_state_dict' in ckpt:
            model.load_state_dict(ckpt['model_state_dict'])
        else:
            model.load_state_dict(ckpt)
        model.eval().to(device)
        has_model = True
    except Exception as e:
        print(f'  ! 模型加载失败，fig9 跳过真实预测: {e}')
        has_model = False

    for row, cls in enumerate(CLASS_NAMES):
        img_name = val_imgs[cls] + '.jpg'
        img_path = val_dir / img_name
        if not img_path.exists():
            for sp in val_dir.glob(f'*{cls.lower()}*.jpg'):
                img_path = sp
                break

        img = Image.open(img_path).convert('RGB')
        img_w, img_h = img.size

        # ---- 左：模型预测 ----
        ax = axes[row, 0]
        ax.imshow(img)
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor('#d1d5db'); spine.set_linewidth(1.2)
        ax.set_title(f'预测 ({cls})', fontsize=12, fontweight='bold',
                     color=cls_color[cls], pad=8)

        if has_model:
            transform = T.Compose([T.ToTensor()])
            tensor = transform(img).to(device).unsqueeze(0)
            with torch.no_grad():
                pred = model(tensor)[0]
            score_thr = 0.3
            for box, label, score in zip(pred['boxes'], pred['labels'], pred['scores']):
                if score < score_thr:
                    continue
                # 0=background
                cls_id = label.item() - 1
                if cls_id < 0 or cls_id >= len(CLASS_NAMES):
                    continue
                pred_cls = CLASS_NAMES[cls_id]
                x1, y1, x2, y2 = box.tolist()
                color = CLASS_COLORS[cls_id]
                rect = mpatches.Rectangle((x1, y1), x2 - x1, y2 - y1,
                                          linewidth=2.5, edgecolor=color,
                                          facecolor='none')
                ax.add_patch(rect)
                ax.text(x1, max(y1 - 4, 12), f'{pred_cls} {score:.2f}',
                        fontsize=10, color='white', fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.25', facecolor=color,
                                  edgecolor='none', alpha=0.9))

        # ---- 右：真实标签 ----
        ax = axes[row, 1]
        ax.imshow(img)
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor('#d1d5db'); spine.set_linewidth(1.2)
        ax.set_title(f'真实 ({cls})', fontsize=12, fontweight='bold',
                     color=cls_color[cls], pad=8)

        # 读 VOC XML
        from xml.etree import ElementTree as ET
        xml_path = Path(_args.data_root) / 'Annotations' / (val_imgs[cls] + '.xml')
        if xml_path.exists():
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for obj in root.findall('object'):
                name = obj.find('name').text
                bbox = obj.find('bndbox')
                x1 = float(bbox.find('xmin').text)
                y1 = float(bbox.find('ymin').text)
                x2 = float(bbox.find('xmax').text)
                y2 = float(bbox.find('ymax').text)
                color = cls_color.get(name, COLORS['neutral'])
                rect = mpatches.Rectangle((x1, y1), x2 - x1, y2 - y1,
                                          linewidth=2.5, edgecolor=color,
                                          facecolor='none', linestyle='-')
                ax.add_patch(rect)
                ax.text(x1, max(y1 - 4, 12), f' {name} ',
                        fontsize=10, color='white', fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.25', facecolor=color,
                                  edgecolor='none', alpha=0.9))

    plt.tight_layout()
    plt.subplots_adjust(top=0.93, hspace=0.25, wspace=0.05)
    plt.savefig(FIG_DIR / 'fig9_detection_results.png', dpi=120, bbox_inches='tight',
                facecolor='white', pad_inches=0.1)
    plt.close()
    print('  ✓ fig9_detection_results.png')

# ===================== 图 10: 各类别 P/R/F1 =====================
def fig10_per_class_metrics():
    with open(FIG_DIR / 'per_class_metrics.json') as f:
        metrics = json.load(f)

    classes = list(metrics.keys())
    P = [metrics[c]['P'] * 100 for c in classes]
    R = [metrics[c]['R'] * 100 for c in classes]
    F1 = [metrics[c]['F1'] * 100 for c in classes]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    x = np.arange(len(classes))
    w = 0.27

    bars1 = ax.bar(x - w, P, w, label='Precision', color=COLORS['primary'],
                   edgecolor='white', linewidth=1.2)
    bars2 = ax.bar(x,     R, w, label='Recall',    color=COLORS['dachshund'],
                   edgecolor='white', linewidth=1.2)
    bars3 = ax.bar(x + w, F1, w, label='F1',        color=COLORS['corgi'],
                   edgecolor='white', linewidth=1.2)

    # 标签放在柱顶上方
    for bars in [bars1, bars2, bars3]:
        for b in bars:
            h = b.get_height()
            if h == 0:
                # 0 值放在柱底
                ax.text(b.get_x() + b.get_width()/2, 1.5, '0',
                        ha='center', va='bottom', fontsize=9, color=COLORS['sub'])
            else:
                ax.text(b.get_x() + b.get_width()/2, h + 2, f'{h:.0f}',
                        ha='center', va='bottom', fontsize=10, fontweight='bold',
                        color=COLORS['text'])

    # 在每类上用透明色背景
    for i, c in enumerate(classes):
        ax.axvspan(i - 0.5, i + 0.5, alpha=0.05, color=CLASS_COLORS[i], zorder=0)

    ax.set_xticks(x)
    ax.set_xticklabels(classes, fontsize=12, fontweight='bold')
    ax.set_ylabel('百分比 (%)', fontsize=12, fontweight='bold')
    ax.set_title('验证集各类别 Precision / Recall / F1 (conf=0.3, IoU=0.5)',
                 fontsize=13, fontweight='bold', pad=12)
    ax.set_ylim(0, 120)
    ax.legend(loc='upper right', fontsize=11, ncol=3)
    soft_grid(ax)
    setup_clean_axes(ax)

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig10_per_class_metrics.png', dpi=160, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print('  ✓ fig10_per_class_metrics.png')

# ===================== 图 11: 错误案例 =====================
def fig11_error_cases():
    """2 个 case：漏检和误检"""
    from xml.etree import ElementTree as ET
    from torchvision.models.detection import fasterrcnn_resnet50_fpn
    from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
    import torch
    from torchvision import transforms as T

    val_dir = Path(_args.data_root) / 'JPEGImages'

    # 选 2 张多目标的 dachshund 图（已知有漏检）
    case_files = [
        'dachshund_dachshund_003',
        'dachshund_dachshund_006',
    ]

    try:
        device = 'cpu'
        model = fasterrcnn_resnet50_fpn(weights=None)
        in_features = model.roi_heads.box_predictor.cls_score.in_features
        model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes=4)
        ckpt = torch.load(Path(_args.model).resolve(),
                          map_location=device, weights_only=False)
        if isinstance(ckpt, dict) and 'model_state_dict' in ckpt:
            model.load_state_dict(ckpt['model_state_dict'])
        else:
            model.load_state_dict(ckpt)
        model.eval().to(device)
        has_model = True
    except Exception as e:
        print(f'  ! 模型加载失败: {e}')
        has_model = False

    fig, axes = plt.subplots(2, 1, figsize=(11, 11))
    fig.suptitle('检测错误案例分析 (虚线=GT 真实框，实线=模型预测框)',
                 fontsize=14, fontweight='bold', color=COLORS['text'], y=0.995)

    for i, base in enumerate(case_files):
        ax = axes[i]
        img_path = val_dir / (base + '.jpg')
        img = Image.open(img_path).convert('RGB')
        ax.imshow(img)
        ax.set_xticks([]); ax.set_yticks([])

        # 标题：漏检/错检 统计
        gt_count, pred_count = 0, 0

        # GT
        xml_path = Path(_args.data_root) / 'Annotations' / (base + '.xml')
        if xml_path.exists():
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for obj in root.findall('object'):
                name = obj.find('name').text
                bbox = obj.find('bndbox')
                x1 = float(bbox.find('xmin').text)
                y1 = float(bbox.find('ymin').text)
                x2 = float(bbox.find('xmax').text)
                y2 = float(bbox.find('ymax').text)
                gt_count += 1
                color = cls_color_map = CLASS_COLORS[CLASS_NAMES.index(name)]
                rect = mpatches.Rectangle((x1, y1), x2 - x1, y2 - y1,
                                          linewidth=2.5, edgecolor=color,
                                          facecolor='none', linestyle='--')
                ax.add_patch(rect)
                ax.text(x1, y1 - 4, f'GT:{name}', fontsize=9, color='white',
                        fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.2', facecolor=color,
                                  edgecolor='none', alpha=0.7))

        # Pred
        if has_model:
            transform = T.Compose([T.ToTensor()])
            tensor = transform(img).unsqueeze(0)
            with torch.no_grad():
                pred = model(tensor)[0]
            for box, label, score in zip(pred['boxes'], pred['labels'], pred['scores']):
                if score < 0.3:
                    continue
                cls_id = label.item() - 1
                if cls_id < 0 or cls_id >= len(CLASS_NAMES):
                    continue
                pred_count += 1
                x1, y1, x2, y2 = box.tolist()
                color = CLASS_COLORS[cls_id]
                rect = mpatches.Rectangle((x1, y1), x2 - x1, y2 - y1,
                                          linewidth=2.5, edgecolor=color,
                                          facecolor='none', linestyle='-')
                ax.add_patch(rect)
                ax.text(x2, y1 - 4, f'{CLASS_NAMES[cls_id]}:{score:.2f}',
                        fontsize=9, color='white', fontweight='bold',
                        ha='right',
                        bbox=dict(boxstyle='round,pad=0.2', facecolor=color,
                                  edgecolor='none', alpha=0.7))

        missed = max(0, gt_count - pred_count)
        wrong = max(0, pred_count - gt_count)
        ax.set_title(f'案例 {i+1}: {base}  (GT={gt_count}, 预测={pred_count}, '
                     f'漏检 {missed}, 错检 {wrong})',
                     fontsize=11, fontweight='bold', pad=8, loc='left')

    plt.tight_layout()
    plt.subplots_adjust(top=0.93, hspace=0.20)
    plt.savefig(FIG_DIR / 'fig11_error_cases.png', dpi=120, bbox_inches='tight',
                facecolor='white', pad_inches=0.1)
    plt.close()
    print('  ✓ fig11_error_cases.png')

# ===================== 图 12: 代码片段 =====================
def fig12_code():
    """用 PIL 渲染代码片段（保证 CJK 正常）"""
    code_lines = [
        ('# Faster R-CNN 训练核心 (PyTorch + torchvision)',            COLORS['corgi']),
        ('import torch',                                                None),
        ('import torch.optim as optim',                                 None),
        ('from torchvision.models.detection import fasterrcnn_resnet50_fpn', None),
        ('from torchvision.models.detection.faster_rcnn import FastRCNNPredictor', None),
        ('',                                                            None),
        ('# 1. 加载 COCO 预训练 backbone',                               COLORS['corgi']),
        ("model = fasterrcnn_resnet50_fpn(weights='DEFAULT')",         None),
        ('',                                                            None),
        ('# 2. 替换检测头：3 类别 + 背景',                                COLORS['corgi']),
        ('in_features = model.roi_heads.box_predictor.cls_score.in_features', None),
        ('model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes=4)', None),
        ('',                                                            None),
        ('# 3. 训练配置 (CPU, 10 epochs, 55 训练 / 14 验证)',              COLORS['corgi']),
        ("device = torch.device('cpu')   # MPS 在本机稳定性问题",       None),
        ('model.to(device)',                                            None),
        ('optimizer = optim.SGD(params, lr=5e-4, momentum=0.9, weight_decay=5e-4)', None),
        ('lr_scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)', None),
        ('',                                                            None),
        ('# 4. 用 torchmetrics 算 mAP',                                  COLORS['corgi']),
        ('from torchmetrics.detection.mean_ap import MeanAveragePrecision', None),
        ("metric = MeanAveragePrecision(box_format='xyxy')",            None),
    ]

    # 字体：跨平台 fallback（找系统中存在的 CJK + 等宽字体）
    import platform
    _sys = platform.system()
    _CJK_FONT_CANDIDATES = [
        # macOS
        '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
        '/Library/Fonts/Arial Unicode.ttf',
        '/System/Library/Fonts/PingFang.ttc',
        # Windows
        'C:/Windows/Fonts/msyh.ttc',       # 微软雅黑
        'C:/Windows/Fonts/msyh.ttf',
        'C:/Windows/Fonts/simhei.ttf',     # 黑体
        'C:/Windows/Fonts/simsun.ttc',
        'C:/Windows/Fonts/simfang.ttf',
        # Linux
        '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/wqy-zenhei/wqy-zenhei.ttc',
    ]
    _MONO_FONT_CANDIDATES = [
        # macOS
        '/System/Library/Fonts/Menlo.ttc',
        '/System/Library/Fonts/Courier New.ttf',
        '/Library/Fonts/Courier New.ttf',
        # Windows
        'C:/Windows/Fonts/consola.ttf',
        'C:/Windows/Fonts/cour.ttf',
        'C:/Windows/Fonts/courier.ttf',
        # Linux
        '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf',
    ]
    def _first_existing(paths):
        for p in paths:
            if Path(p).exists():
                return p
        return None
    font_path = _first_existing(_MONO_FONT_CANDIDATES) or _first_existing(_CJK_FONT_CANDIDATES)
    if font_path is None:
        raise FileNotFoundError(
            f'No usable font found on {_sys}. Install one of:\n'
            + '\n'.join(_MONO_FONT_CANDIDATES[:5]))
    print(f'[fig12_code] Using font: {font_path}')
    font = ImageFont.truetype(font_path, 18)
    bold_font = ImageFont.truetype(font_path, 18)

    line_h = 28
    pad_x, pad_y = 36, 30
    title_h = 50

    max_w = max(_measure(line, font, bold_font) for line, _ in code_lines)

    img_w = int(max_w + 2 * pad_x)
    img_h = title_h + line_h * len(code_lines) + 2 * pad_y

    img = Image.new('RGB', (img_w, img_h), (30, 41, 59))   # slate-800
    draw = ImageDraw.Draw(img)

    # 顶部标题条
    draw.rectangle([0, 0, img_w, title_h], fill=(15, 23, 42))
    # 三个小圆点（仿 macOS 窗口）
    for cx, color in zip([22, 44, 66],
                          [(239, 68, 68), (245, 158, 11), (16, 185, 129)]):
        draw.ellipse([cx - 7, 22, cx + 7, 36], fill=color)
    draw.text((90, 14), 'train_faster_rcnn.py', fill=(203, 213, 225), font=font)

    # 代码行
    y = title_h + pad_y
    for i, (line, color) in enumerate(code_lines):
        x = pad_x
        if line.startswith('#'):
            # 注释：浅灰色
            draw.text((x, y), line, fill=(148, 163, 184), font=font)
        elif color is not None and color == COLORS['corgi']:
            draw.text((x, y), line, fill=(148, 163, 184), font=font)
        else:
            # 高亮关键字 + 普通文字（简化：直接用浅色）
            draw.text((x, y), line, fill=(226, 232, 240), font=font)
        y += line_h

    img.save(FIG_DIR / 'fig12_code.png', 'PNG', optimize=True)
    print('  ✓ fig12_code.png')

def _measure(line, font, bold_font):
    """粗略测量文字宽度"""
    return max(font.getlength(line), bold_font.getlength(line))

# ===================== 入口 =====================
if __name__ == '__main__':
    print('=== 生成论文图表 (v2 - 现代统一风格) ===')
    fig1_architecture()
    fig2_rpn()
    fig3_data_samples()
    fig4_preprocessing()
    fig5_class_distribution()
    fig6_split_pie()
    fig7_training_curves()
    fig8_loss_components()
    fig9_detection_results()
    fig10_per_class_metrics()
    fig11_error_cases()
    fig12_code()
    print('=== 完成 ===')
