#!/usr/bin/env python3
"""
3_split_dataset.py
把 raw_frames + annotations 拆成 VOC 格式训练集 + 验证集
- 输入:
    raw_frames/<class>/xxx.jpg     (筛选后的好帧)
    annotations/<class>/xxx.xml    (labelImg 导出的 VOC 标注)
- 输出:
    DogBreed-150/
      JPEGImages/xxx.jpg
      Annotations/xxx.xml
      ImageSets/Main/train.txt
      ImageSets/Main/val.txt
      labels.txt
"""
import os, shutil, random
from pathlib import Path

random.seed(42)

PROJECT = Path(__file__).resolve().parent.parent
RAW_IMG = PROJECT / 'raw_frames'
RAW_ANN = PROJECT / 'annotations'
OUT = PROJECT / 'DogBreed-150'
TRAIN_RATIO = 0.8  # 80/20 拆分
CLASSES = ['Husky', 'Dachshund', 'Corgi']

def collect():
    """按 jpg 找 xml（labelImg 命名一致）"""
    pairs = []
    for cls_dir in RAW_IMG.iterdir():
        if not cls_dir.is_dir():
            continue
        cls = cls_dir.name
        for img in cls_dir.glob('*.jpg'):
            stem = img.stem
            xml = RAW_ANN / cls / f'{stem}.xml'
            if not xml.exists():
                print(f'  [skip] {img.name} 没有 XML 标注')
                continue
            pairs.append((cls, img, xml))
    return pairs

def main():
    pairs = collect()
    if not pairs:
        print('错误: 没找到任何 (jpg, xml) 对')
        print('  请确认 raw_frames/ 和 annotations/ 下文件已配对')
        return
    print(f'共找到 {len(pairs)} 张已标注图')

    random.shuffle(pairs)
    n_train = int(len(pairs) * TRAIN_RATIO)
    splits = {'train': pairs[:n_train], 'val': pairs[n_train:]}

    # 清空旧目录
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'JPEGImages').mkdir(parents=True)
    (OUT / 'Annotations').mkdir(parents=True)
    (OUT / 'ImageSets/Main').mkdir(parents=True)

    for split_name, items in splits.items():
        with open(OUT / 'ImageSets/Main' / f'{split_name}.txt', 'w') as f:
            for cls, img, xml in items:
                stem = img.stem
                # 文件名加类别前缀，避免不同类有同名文件冲突
                new_name = f'{cls.lower()}_{stem}'
                shutil.copy(img, OUT / 'JPEGImages' / f'{new_name}.jpg')
                # 修改 XML 内的 filename 与 path
                xml_text = xml.read_text(encoding='utf-8')
                xml_text = xml_text.replace(
                    f'<filename>{img.name}</filename>',
                    f'<filename>{new_name}.jpg</filename>',
                )
                xml_text = xml_text.replace(
                    f'{img.name}', f'{new_name}.jpg',
                )
                (OUT / 'Annotations' / f'{new_name}.xml').write_text(
                    xml_text, encoding='utf-8'
                )
                f.write(new_name + '\n')
        print(f'  {split_name}: {len(items)} 张')

    # labels.txt（必须 background 在第一行）
    with open(OUT / 'labels.txt', 'w') as f:
        f.write('background\n')
        for c in CLASSES:
            f.write(c + '\n')

    # 统计 (目录名是小写，CLASSES 是大写，map 一下)
    cls_count = {c: 0 for c in CLASSES}
    cls_map = {c.lower(): c for c in CLASSES}
    for cls, _, _ in pairs:
        cls_count[cls_map.get(cls, cls)] = cls_count.get(cls_map.get(cls, cls), 0) + 1
    print()
    print('类别分布:')
    for c, n in cls_count.items():
        print(f'  {c:18s} {n:4d}')

    # 拆分后每类 train/val 数量
    split_cls_count = {s: {c: 0 for c in CLASSES} for s in splits}
    for s, items in splits.items():
        for cls, _, _ in items:
            split_cls_count[s][cls_map.get(cls, cls)] += 1
    print()
    print('拆分后每类数量:')
    for s in ['train', 'val']:
        print(f'  [{s}]')
        for c, n in split_cls_count[s].items():
            print(f'    {c:18s} {n:4d}')
    print()
    print(f'输出目录: {OUT}')

if __name__ == '__main__':
    main()