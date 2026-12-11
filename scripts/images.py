"""Bank image bundles (data/img/*.js) -> public/img/<bundle>/<name>.webp (lossless). Usage: python3 scripts/images.py "<Question Bank folder>" [...]"""
import sys, re, json, base64, io, pathlib
from multiprocessing import Pool
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent.parent / 'public' / 'img'
def one(f):
    f = pathlib.Path(f)
    m = re.match(r'QBIMG_LOADED\("([^"]+)",(\{.*\})\);?\s*$', f.read_text(encoding='utf-8'), re.S)
    if not m: return f.name, -1
    dest = OUT / f.stem; dest.mkdir(parents=True, exist_ok=True); n = 0
    for name, data in json.loads(m.group(2)).items():
        t = dest / (pathlib.Path(name).stem + '.webp')
        if not t.exists(): Image.open(io.BytesIO(base64.b64decode(data.split(',', 1)[1]))).convert('RGB').save(t, 'WEBP', lossless=True, method=4)
        n += 1
    return f.name, n
if __name__ == '__main__':
    fs = [str(f) for b in sys.argv[1:] for f in sorted((pathlib.Path(b) / 'data' / 'img').glob('*.js'))]
    with Pool(2) as p:
        tot = 0
        for name, n in p.imap_unordered(one, fs): tot += max(n, 0)
    print('bundles', len(fs), 'images', tot)
