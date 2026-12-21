#!/usr/bin/env python3
"""Cek anti-divergensi skill inti + pendukung Atlas (2026-12-21).

Hanya membaca; tidak menulis apa pun.
FAIL bila:
- entri custom-skills untuk skill inti/pendukung bukan symlink ke repo
  atlas-chronicle, atau ada folder .bak-* skill inti di jalur aktif;
- skill inti/pendukung di repo tidak punya berkas VERSION (ada dan tidak kosong);
- frontmatter SKILL.md tidak ada, tidak punya `name:`, atau `name:`
  tidak cocok dengan nama folder skill.
Jalankan: python3 tools/cek_skill_kanonik.py [--custom ~/workspace/custom-skills]
"""
import argparse, os, pathlib, re, sys
INTI = ["assembly-and-delivery","atlas-chronicle-engine",
 "map-creator","map-timeline","nano-banana-artwork","pencipta-bgm-sfx",
 "produksi-vo","review_kontinuitas","script-forge","story-and-shots","video-qa"]
# footage-finder diturunkan inti -> pendukung 2026-12-21 (vonis Skipper):
# penjaga lisensi + cek masa gambar asli; footage tidak wajib format Atlas.
# Tetap di repo + symlink custom-skills, jadi tetap dicek kanoniknya.
PENDUKUNG = ["footage-finder"]

def frontmatter_name(skill_md):
    """Nama dari frontmatter YAML di kepala SKILL.md, atau None."""
    try:
        lines = skill_md.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"name:\s*(.+?)\s*$", line)
        if m:
            return m.group(1).strip().strip("'\"")
    return None

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--custom",default=str(pathlib.Path.home()/"workspace/custom-skills"))
    ap.add_argument("--repo",default=str(pathlib.Path(__file__).resolve().parent.parent))
    a=ap.parse_args(); custom=pathlib.Path(a.custom); repo=pathlib.Path(a.repo); bad=[]
    for s in INTI + PENDUKUNG:
        p=custom/s; target=repo/"skills"/s
        if not p.is_symlink(): bad.append(f"{s}: bukan symlink ({p})")
        elif pathlib.Path(os.path.realpath(p)) != pathlib.Path(os.path.realpath(target)):
            bad.append(f"{s}: symlink ke {os.path.realpath(p)}, bukan {target}")
        version = target/"VERSION"
        if not version.is_file():
            bad.append(f"{s}: VERSION tidak ada ({version})")
        elif not version.read_text(encoding="utf-8").strip():
            bad.append(f"{s}: VERSION kosong ({version})")
        name = frontmatter_name(target/"SKILL.md")
        if name is None:
            bad.append(f"{s}: frontmatter SKILL.md tidak ada / tanpa name: ({target/'SKILL.md'})")
        elif name != s:
            bad.append(f"{s}: frontmatter name '{name}' tidak cocok nama folder '{s}'")
    for p in custom.glob("*.bak-*"):
        if any(p.name.startswith(s+".bak") for s in INTI + PENDUKUNG): bad.append(f"{p.name}: folder .bak di jalur aktif")
    if bad:
        print("FAIL cek skill kanonik:"); [print(" -",b) for b in bad]; return 1
    print(f"OK {len(INTI)} skill inti + {len(PENDUKUNG)} pendukung symlink ke repo, VERSION ada, frontmatter name cocok folder, tanpa .bak aktif"); return 0
if __name__=="__main__": sys.exit(main())
