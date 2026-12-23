"""Run the ORIGINAL perakitan-akhir/render_prolog_<ver>_20261215.py on the test asset tree, dumping selected frames as PNG
(no ffmpeg video, no audio). Frame selection: the 12 contact-sheet frames + extra times (seconds) + every STRIDE-th frame.
Usage: python run_legacy.py <engine_root> <test_tree> <out_dir> [extra_seconds,comma] [stride_frames]
Env: PYTHONHASHSEED=0 (v3 label seeds), LEGACY_VER=v5 (default; production prolog = v5, Skipper 2026-12-16 "pakai prolog yang terakhir")."""
import sys, os
root, tree, outd = sys.argv[1], sys.argv[2], sys.argv[3]
extra = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] else []
stride = int(sys.argv[5]) if len(sys.argv) > 5 else 0
VER = os.environ.get('LEGACY_VER', 'v5')
src = open(os.path.join(root, 'perakitan-akhir', 'render_prolog_%s_20261215.py' % VER), encoding='utf8').read()
for marker in ('# audio: VO verbatim', '# audio'):
    if marker in src: src = src[:src.index(marker)]; break
src = src.replace(", features=['smcp']", '')   # labels are upper-case: smcp is a no-op; original needs libraqm which some Pillow builds lack
src = src.replace("'/tmp/mask-zara-kota.png'", "'zara-kota.png'")
a = src.index("silent = '/tmp/render-prolog-"); b = src.index("sheet_times =")
src = src[:a] + "proc = None\n" + src[b:]
SELX = ("SEL = sorted(set([int(round(s*FPS)) for s in sheet_times] + [int(round(s*FPS)) for s in EXTRA]"
        " + (list(range(0, N, STRIDE)) if STRIDE else [])))\nfor i in SEL:")
if "for i in _times:" in src: src = src.replace("for i in _times:", SELX, 1)
else: src = src.replace("for i in range(N):", SELX, 1)
src = src.replace("    proc.stdin.write(frame.tobytes())\n", "    frame.save(os.path.join(OUTD, 'f%05d.png' % i))\n")
src = src.replace("proc.stdin.close(); proc.wait()\n", "")
src = "EXTRA=%r\nOUTD=%r\nSTRIDE=%r\n" % (extra, outd, stride) + src
os.makedirs(outd, exist_ok=True); work = os.path.join(tree, 'work'); os.chdir(work)
exec(compile(src, 'render_prolog_legacy', 'exec'), {'__name__': '__main__'})
