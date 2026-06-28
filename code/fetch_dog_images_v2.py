"""fetch_dog_images_v2.py — 限速友好版"""
import urllib.request, urllib.parse, json, os, time, sys
from pathlib import Path

CLASSES = {
    'goldenretriever': ['Golden Retriever dog', 'Golden Retriever puppy', 'Golden Retriever standing'],
    'corgi': ['Pembroke Welsh Corgi', 'Corgi dog standing', 'Corgi puppy'],
}

OUT = Path('/Users/ahs/Documents/文档/dog_detection_dataset/raw_frames')
PER_CLASS = 35   # 不贪多，先下 35 张
SLEEP = 2.5     # 每次请求间隔
RETRY_429_SLEEP = 45  # 429 后等多久

def api_get(params):
    base = 'https://commons.wikimedia.org/w/api.php'
    url = base + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh) DogResearch/1.0',
        'Accept': 'application/json',
    })
    while True:
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print(f'    [429] sleep {RETRY_429_SLEEP}s...')
                time.sleep(RETRY_429_SLEEP)
                continue
            raise

def search_files(query, limit=50):
    data = api_get({
        'action': 'query', 'format': 'json',
        'list': 'search', 'srsearch': query,
        'srnamespace': 6, 'srlimit': limit,
    })
    return [r['title'] for r in data.get('query', {}).get('search', [])
            if r['title'].lower().endswith(('.jpg', '.jpeg', '.png'))]

def get_image_url(title):
    data = api_get({
        'action': 'query', 'format': 'json',
        'prop': 'imageinfo', 'iiprop': 'url',
        'iiurlwidth': 800, 'titles': title,
    })
    pages = data.get('query', {}).get('pages', {})
    for p in pages.values():
        infos = p.get('imageinfo', [])
        if infos:
            return infos[0].get('thumburl') or infos[0].get('url')
    return None

def download(url, out_path):
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh) DogResearch/1.0'
        })
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        if len(data) < 5000:
            return False
        out_path.write_bytes(data)
        return True
    except Exception as e:
        print(f'    ERR: {e}')
        return False

def main():
    summary = {}
    for cls, queries in CLASSES.items():
        out_dir = OUT / cls
        out_dir.mkdir(parents=True, exist_ok=True)

        # 已下载数（避免重复）
        existing = len(list(out_dir.glob('*')))
        if existing >= PER_CLASS:
            print(f'  [{cls}] 已下载 {existing} 张, 跳过')
            summary[cls] = existing
            continue

        all_titles = []
        for q in queries:
            print(f'  [{cls}] query "{q}" ...')
            titles = search_files(q, limit=PER_CLASS)
            print(f'    -> {len(titles)} 候选')
            all_titles.extend(titles)
            time.sleep(SLEEP)

        seen = set()
        unique = []
        for t in all_titles:
            if t not in seen:
                seen.add(t)
                unique.append(t)

        ok = existing
        start_idx = existing
        for i, title in enumerate(unique):
            if ok >= PER_CLASS:
                break
            try:
                url = get_image_url(title)
                if not url:
                    continue
                ext = url.split('.')[-1].split('?')[0].lower()
                if ext not in ('jpg', 'jpeg', 'png'):
                    ext = 'jpg'
                out_path = out_dir / f'{cls}_{start_idx + ok:03d}.{ext}'
                # 跳过已存在
                if out_path.exists():
                    ok += 1
                    continue
                if download(url, out_path):
                    ok += 1
                    if ok % 5 == 0:
                        print(f'    [{cls}] {ok}/{PER_CLASS}')
                time.sleep(SLEEP)
            except Exception as e:
                print(f'    skip {title}: {e}')
                time.sleep(SLEEP)
        summary[cls] = ok
        print(f'  -> {cls}: 共 {ok} 张')

    print()
    print('=== 总览 ===')
    for c, n in summary.items():
        print(f'  {c}: {n}')

if __name__ == '__main__':
    main()