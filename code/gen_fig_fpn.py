"""Generate FPN (Feature Pyramid Network) architecture diagram for Section 3.2.3.

Layout (top-down + lateral):
- Bottom-up pathway (left, ascending): P2 -> P3 -> P4 -> P5 feature maps from ResNet stages
- Top-down pathway (right, descending): with upsampling
- Lateral connections (horizontal, 1x1 conv): merge bottom-up to top-down
- Each pyramid level produces same spatial size as bottom-up counterpart
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrow, FancyBboxPatch
import numpy as np

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# Color palette matching v2 figures
COL_PRIMARY = '#4f46e5'   # FPN top-down
COL_ACCENT  = '#f59e0b'   # bottom-up backbone
COL_NEUTRAL = '#94a3b8'
COL_TEXT    = '#1f2937'
COL_SUB     = '#6b7280'
COL_BG      = '#f9fafb'

fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 11)
ax.set_ylim(0, 6.2)
ax.axis('off')

# ----- Column geometry -----
# Bottom-up (backbone stages) at x ∈ [0.8, 2.4]
# Top-down at x ∈ [4.6, 6.2]
# Output pyramid at x ∈ [8.0, 9.6]

def stage_box(ax, x, y, w, h, label, sub=None, color=COL_ACCENT, fc=None, ec=None, lw=1.8, fs=11):
    """Draw a rounded rectangle representing a feature map stage."""
    face = fc if fc else 'white'
    edge = ec if ec else color
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                         facecolor=face, edgecolor=edge, linewidth=lw)
    ax.add_patch(box)
    # Label centered
    ax.text(x + w/2, y + h/2 + (0.10 if sub else 0), label,
            ha='center', va='center', fontsize=fs, fontweight='bold', color=COL_TEXT)
    if sub:
        ax.text(x + w/2, y + h/2 - 0.16, sub,
                ha='center', va='center', fontsize=8.5, color=COL_SUB, style='italic')

# ----- Title -----
ax.text(5.5, 5.95, '图 3  特征金字塔网络（FPN）自底向上与自顶向下融合流程',
        ha='center', va='center', fontsize=12.5, fontweight='bold', color=COL_TEXT)

# ----- Stages: P2, P3, P4, P5 -----
# Spatial size decreases as we go up; draw decreasing heights for visual clarity
stage_y_bu = [1.50, 2.30, 3.10, 3.90]   # bottom-up y positions
stage_y_td = [3.90, 3.10, 2.30, 1.50]   # top-down (mirrored)
stage_heights = [0.55, 0.65, 0.75, 0.85]  # taller = larger feature map
labels = ['C5', 'C4', 'C3', 'C2']
sizes  = ['stride 32', 'stride 16', 'stride 8', 'stride 4']

# ---- Bottom-up pathway (left column) ----
ax.text(1.6, 5.30, '自底向上（Backbone）',
        ha='center', va='center', fontsize=10, fontweight='bold', color=COL_ACCENT)
ax.text(1.6, 0.55, 'ResNet-50 各阶段特征图',
        ha='center', va='center', fontsize=9, color=COL_SUB, style='italic')

for i in range(4):
    y = stage_y_bu[i]
    h = stage_heights[i]
    stage_box(ax, 0.8, y, 1.6, h, labels[i], sizes[i], color=COL_ACCENT,
              fc=COL_BG, lw=1.6)

# vertical arrows between C5 → C4 (in column, bottom to top)
for i in range(3):
    y_start = stage_y_bu[i] + 0.04
    y_end = stage_y_bu[i+1] - 0.02
    arrow = FancyArrow(1.6, y_start, 0, y_end - y_start, width=0.06,
                       head_width=0.18, head_length=0.10, length_includes_head=True,
                       color=COL_ACCENT, alpha=0.7)
    ax.add_patch(arrow)

# ----- Middle column: 1x1 lateral conv + 2x upsample -----
# Lateral (1x1 conv): C_i -> M_i at x ∈ [3.0, 4.0]
# Top-down: P5 (no upsample) -> P4 (2x up) -> P3 (2x up) -> P2 (2x up)
ax.text(5.0, 5.30, '横向连接 + 自顶向下',
        ha='center', va='center', fontsize=10, fontweight='bold', color=COL_PRIMARY)

# Lateral 1x1 conv blocks (small squares at x=3.0-4.0)
for i in range(4):
    y = stage_y_bu[i]
    h = stage_heights[i]
    cy = y + h/2
    # 1x1 conv rectangle (small)
    ax.add_patch(FancyBboxPatch((3.10, cy-0.10), 0.85, 0.20,
                                boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor='white', edgecolor=COL_NEUTRAL, linewidth=1.0))
    ax.text(3.525, cy, '1×1 conv',
            ha='center', va='center', fontsize=8.5, color=COL_TEXT)

    # Horizontal arrow from bottom-up stage to lateral conv
    arrow = FancyArrow(2.45, cy, 0.55, 0, width=0.04,
                       head_width=0.10, head_length=0.08, length_includes_head=True,
                       color=COL_NEUTRAL, alpha=0.85)
    ax.add_patch(arrow)

# Top-down pathway at x ∈ [4.4, 6.0]
# P5 (just M5), P4 (M5 upsampled + M4), P3 (P4 upsampled + M3), P2 (P3 upsampled + M2)
# Order from top (P5) to bottom (P2):
for i in range(4):
    y = stage_y_td[i]
    h = stage_heights[i]
    stage_box(ax, 4.30, y, 1.6, h, f'P{5-i}', f'channel=256', color=COL_PRIMARY,
              fc='#eef2ff', lw=1.6)

# "+" nodes where merge happens (between lateral and top-down) at x ∈ [4.10, 4.30]
for i in range(4):
    y = stage_y_td[i]
    h = stage_heights[i]
    cy = y + h/2
    # + symbol
    ax.add_patch(mpatches.Circle((4.20, cy), 0.10, facecolor='white',
                                 edgecolor=COL_PRIMARY, linewidth=1.4))
    ax.text(4.20, cy, '+', ha='center', va='center', fontsize=11,
            fontweight='bold', color=COL_PRIMARY)

# Up-sample arrows (2x up) between P5->P4, P4->P3, P3->P2
for i in range(3):
    y_start = stage_y_td[i] - 0.04    # above (higher position, smaller index means higher in image)
    y_end = stage_y_td[i+1] + 0.02
    arrow = FancyArrow(5.10, y_start, 0, y_end - y_start, width=0.05,
                       head_width=0.14, head_length=0.10, length_includes_head=True,
                       color=COL_PRIMARY, alpha=0.7)
    ax.add_patch(arrow)
    ax.text(5.30, (y_start + y_end)/2, '2×\nupsample',
            ha='left', va='center', fontsize=7.5, color=COL_PRIMARY, style='italic')

# ----- Right column: 3x3 conv to produce final pyramid outputs -----
ax.text(9.20, 5.30, '多尺度输出金字塔',
        ha='center', va='center', fontsize=10, fontweight='bold', color=COL_PRIMARY)

# 3x3 conv on each top-down stage to produce final P2..P5 outputs
for i in range(4):
    y = stage_y_td[i]
    h = stage_heights[i]
    cy = y + h/2
    # 3x3 conv box
    ax.add_patch(FancyBboxPatch((7.20, cy-0.13), 0.85, 0.26,
                                boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor='white', edgecolor=COL_NEUTRAL, linewidth=1.0))
    ax.text(7.625, cy, '3×3 conv',
            ha='center', va='center', fontsize=8.5, color=COL_TEXT)

    # Horizontal arrow from top-down stage to 3x3 conv
    arrow = FancyArrow(5.95, cy, 1.20, 0, width=0.04,
                       head_width=0.10, head_length=0.08, length_includes_head=True,
                       color=COL_NEUTRAL, alpha=0.85)
    ax.add_patch(arrow)

    # Final output box
    stage_box(ax, 8.30, y, 1.6, h, f'P{5-i}', f'channel=256', color=COL_PRIMARY,
              fc='#e0e7ff', lw=1.8)

# ----- Side legend -----
ax.text(10.40, 3.10, 'RPN\n多尺度\nanchor',
        ha='center', va='center', fontsize=9, color=COL_TEXT, fontweight='bold')
# Brace-like connection lines
for i in range(4):
    y = stage_y_td[i]
    h = stage_heights[i]
    cy = y + h/2
    arrow = FancyArrow(9.95, cy, 0.40, 0, width=0.04,
                       head_width=0.10, head_length=0.08, length_includes_head=True,
                       color=COL_PRIMARY, alpha=0.7)
    ax.add_patch(arrow)

# ----- Footer note -----
ax.text(5.5, 0.20,
        '注：FPN 通过自顶向下 + 横向连接，将低分辨率强语义特征与高分辨率细粒度特征融合，'
        '使 RPN 可在每个金字塔层级独立设置 anchor，覆盖多尺度目标。',
        ha='center', va='center', fontsize=8.5, color=COL_SUB, style='italic')

# ----- Color legend -----
legend_items = [
    mpatches.Patch(facecolor=COL_BG, edgecolor=COL_ACCENT, linewidth=1.4,
                   label='自底向上特征 (C2–C5)'),
    mpatches.Patch(facecolor='#eef2ff', edgecolor=COL_PRIMARY, linewidth=1.4,
                   label='自顶向下特征 (P5→P2)'),
    mpatches.Patch(facecolor='#e0e7ff', edgecolor=COL_PRIMARY, linewidth=1.8,
                   label='最终输出金字塔'),
]
ax.legend(handles=legend_items, loc='lower left', bbox_to_anchor=(0.0, -0.02),
          fontsize=8.5, frameon=False, ncol=3)

plt.tight_layout()
import argparse, os
from pathlib import Path
_parser = argparse.ArgumentParser(description='Generate FPN architecture diagram')
_parser.add_argument('--fig_dir', default='../figures',
                    help='Directory to write the FPN figure PNG (default: ../figures)')
_args = _parser.parse_args()
out_dir = Path(_args.fig_dir).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
out = out_dir / 'fig3_fpn.png'
plt.savefig(out, dpi=200, bbox_inches='tight', facecolor='white', pad_inches=0.18)
print(f'Saved: {out}')
plt.close()

# Verify size
print(f'Size: {os.path.getsize(out)/1024:.1f} KB')