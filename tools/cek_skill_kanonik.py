#!/usr/bin/env python3
"""Cek anti-divergensi skill inti Atlas (2026-12-21).

FAIL bila entri custom-skills untuk skill inti bukan symlink ke repo
atlas-chronicle, atau ada folder .bak-* skill inti di jalur aktif.
Jalankan: python3 tools/cek_skill_kanonik.py [--custom ~/workspace/custom-skills]
"""
import argparse, os, pathlib, sys
INTI = ["assembly-and-delivery","atlas-chronicle-engine","footage-finder",
 "map-creator","map-timeline","nano-banana-artwork","pencipta-bgm-sfx",
 "produksi-vo","review_kontinuitas","script-forge","story-and-shots","video-qa"]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--custom",default=str(pathlib.Path.home()/"workspace/custom-skills"))
    ap.add_argument("--repo",default=str(pathlib.Path(__file__).resolve().parent.parent))
    a=ap.parse_args(); custom=pathlib.Path(a.custom); repo=pathlib.Path(a.repo); bad=[]
    for s in INTI:
        p=custom/s; target=repo/"skills"/s
        if not p.is_symlink(): bad.append(f"{s}: bukan symlink ({p})")
        elif pathlib.Path(os.path.realpath(p)) != pathlib.Path(os.path.realpath(target)):
            bad.append(f"{s}: symlink ke {os.path.realpath(p)}, bukan {target}")
    for p in custom.glob("*.bak-*"):
        if any(p.name.startswith(s+".bak") for s in INTI): bad.append(f"{p.name}: folder .bak di jalur aktif")
    if bad:
        print("FAIL cek skill kanonik:"); [print(" -",b) for b in bad]; return 1
    print(f"OK {len(INTI)} skill inti symlink ke repo, tanpa .bak aktif"); return 0
if __name__=="__main__": sys.exit(main())
