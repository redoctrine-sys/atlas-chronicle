"""Run the ORIGINAL perakitan-akhir/render_prolog_v3_20261215.py on the test asset tree, dumping selected frames as PNG
(no ffmpeg video, no audio). Frame selection: the 12 contact-sheet frames + extra times (seconds).
Usage: python run_legacy.py <engine_root> <test_tree> <out_dir> [extra_seconds,comma] [stride_frames]   (set PYTHONHASHSEED=0 for the label seeds)"""
import sys, os, re
root, tree, outd = sys.argv[1], sys.argv[2], sys.argv[3]; extra = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] else []
stride = int(sys.argv[5]) if len(sys.argv) > 5 else 0
src = open(os.path.join(root, 'perakitan-akhir', 'render_prolog_v3_20261215.py'), encoding='utf8').read()
src = src[:src.index('# audio: VO verbatim')]
src = src.replace("'/tmp/mask-zara-kota.png'", "'zara-kota.png'")
a = src.index("silent = '/tmp/render-prolog-v3-silent.mp4'"); b = src.index("sheet_times =")
src = src[:a] + "proc = None\n" + src[b:]
src = src.replace("for i in range(N):", "SEL = sorted(set([int(round(s*FPS)) for s in sheet_times] + [int(round(s*FPS)) for s in EXTRA] + (list(range(0, N, STRIDE)) if STRIDE else [])))\nfor i in SEL:", 1)
src = src.replace("    proc.stdin.write(frame.tobytes())\n", "    frame.save(os.path.join(OUTD, 'f%05d.png' % i))\n")
src = src.replace("proc.stdin.close(); proc.wait()\n", "")
src = "EXTRA=%r\nOUTD=%r\nSTRIDE=%r\n" % (extra, outd, stride) + src
os.makedirs(outd, exist_ok=True); work = os.path.join(tree, 'work'); os.chdir(work)
exec(compile(src, 'render_prolog_v3_legacy', 'exec'), {'__name__': '__main__'})
