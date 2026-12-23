"""Contact sheet 'full per 6 s': one frame every 6 s of a block, labelled with shot code + block time.
The engine renders the frames (block_engine.py ... --no-video --stride 180); this tool only assembles the pages.
usage: python tools/sheet6.py <render_out_dir> <block_no> <shot_plan.json> [--fps 30] [--per-page 20]"""
import json, os, re, sys, glob
from PIL import Image, ImageDraw, ImageFont
out, blk, plan = sys.argv[1], int(sys.argv[2]), sys.argv[3]
fps = 30; per = 20
if '--fps' in sys.argv: fps = int(sys.argv[sys.argv.index('--fps') + 1])
if '--per-page' in sys.argv: per = int(sys.argv[sys.argv.index('--per-page') + 1])
rows = [r for r in json.load(open(plan, encoding='utf-8'))['baris'] if r['kode'].startswith('B%d-' % blk)]
rows.sort(key=lambda r: r['offset_lokal_dtk'])
def kode_at(t):
    cur = rows[0]['kode']
    for r in rows:
        if r['offset_lokal_dtk'] <= t + 1e-6: cur = r['kode']
    return cur
fr = sorted((int(re.search(r'f(\d+)\.png$', p).group(1)), p) for p in glob.glob(os.path.join(out, 'f*.png')))
try: ft = ImageFont.truetype('arial.ttf', 18)
except Exception: ft = ImageFont.load_default()
cols, tw, th = 4, 480, 270; pages = []
for pi in range(0, len(fr), per):
    chunk = fr[pi:pi + per]; rn = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * tw, rn * (th + 26)), (30, 25, 20)); d = ImageDraw.Draw(sh)
    for k, (i, p) in enumerate(chunk):
        t = i / fps; x, y = (k % cols) * tw, (k // cols) * (th + 26)
        sh.paste(Image.open(p).convert('RGB').resize((tw, th)), (x, y + 26))
        d.text((x + 6, y + 3), '%s  t=%d:%04.1f' % (kode_at(t), int(t // 60), t % 60), font=ft, fill=(255, 240, 200))
    f = os.path.join(out, 'lembar6s-blok%02d-p%d.jpg' % (blk, pi // per + 1)); sh.save(f, quality=88); pages.append(f)
print(len(fr), 'frames ->', len(pages), 'pages'); [print(p) for p in pages]
