#!/usr/bin/env python3
"""Gate aset basi anti-revert Atlas Chronicle (vonis Skipper 2026-12-23 13:56).

Latar: prototipe transisi rel-arc memakai frame war lama
blok4-produksi-war-20261223.png (render 09:23, blok pasukan berbanner)
padahal banner hanya region+tactical dikunci 09:26. Pengaman lama hanya
memeriksa teks aturan/config; aset gambar lama lolos. Gate ini menutup
celah itu:

1. Setiap aset produksi dicatat asal-usulnya di MANIFEST-ASAL-USUL.json
   pada folder aset (path, sha256, waktu render, config hash, versi
   aturan = sha256 ATURAN-AKTIF saat render, level).
2. Aset tanpa catatan, sha berubah tanpa catat ulang, atau dirender
   sebelum kunci relevan terakhir (tools/kunci-aturan.json) = BASI dan
   DITOLAK (exit 1), termasuk placeholder. Bukan peringatan.
3. `checklist` mencetak checklist diff pra-tampil dari tabel aturan
   aktif ATURAN-AKTIF.md, sehingga kunci baru otomatis masuk checklist;
   satu baris tidak terperiksa = tidak boleh diklaim siap.

Pemakaian:
  cek_aset_basi.py catat --level war [--config <file>] <aset>...
  cek_aset_basi.py cek <aset>...        # gate, exit 1 bila ada basi
  cek_aset_basi.py acuan --level region <frame>...  # cocok ciri acuan
  cek_aset_basi.py acuan --verifikasi-manifest      # hash acuan utuh
  cek_aset_basi.py pindai <folder>...   # daftar aset basi di folder
  cek_aset_basi.py checklist            # checklist diff pra-tampil

Level: world/region/tactical/war/micro/panel/still/background/
transisi/lainnya. Aset lama tanpa catatan = basi sampai dirender ulang
atau diverifikasi visual lalu dicatat dengan --terverifikasi.

Perketat review Opus 2026-12-23 sore (butir 12, perintah Skipper
15:57):
- `--terverifikasi` wajib menyebut vonis Skipper bertanggal-jam
  ("Skipper YYYY-MM-DD HH:MM ..."); atestasi pihak lain (Kowalski,
  Opus) TIDAK membebaskan aset dari kunci. Atestasi hanya berlaku untuk
  kunci yang sudah ada saat vonis itu (waktu kunci <= waktu vonis);
  kunci sesudahnya tetap membuat aset basi.
- `catat` wajib `--waktu` render eksplisit; mtime file tidak lagi
  dipakai (file basi yang disalin `cp` mendapat mtime baru).
- Keluaran pratinjau/mockup (nama memuat pratinjau/mockup atau PNG
  bermetadata atlas_status PRATINJAU) ditolak sebagai input final.
- Level still: belum ada kunci aset still bertanggal di ATURAN-AKTIF;
  still hanya terkena kunci '*' sampai Skipper mengunci gaya still
  (tambahkan di kunci-aturan.json saat itu, jangan dikarang).

Preventif acuan tunggal (vonis Skipper 2026-12-23 19:25 "Preventif"):
sheet lima level, frame final, dan config sempat beda versi (world di
sheet masih sea-D sebelum touchup outline+fill D; frame region pucat
lolos karena gate hanya cek asal-usul). Sekarang SATU manifest
tools/acuan-terkunci.json (file+sha256+ciri per level) adalah acuan;
frame peta wajib 1920x1080 dan median tan-nya dalam toleransi target
acuan levelnya (world juga wajib outline pantai sepia terukur), dan
file yang ditarik di manifest ditolak walau tercatat segar.
"""
import re
import argparse
import datetime
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "tools" / "kunci-aturan.json"
ACUAN = ROOT / "tools" / "acuan-terkunci.json"
ATURAN_AKTIF = ROOT / "skills" / "map-timeline" / "ATURAN-AKTIF.md"
MANIFEST_NAME = "MANIFEST-ASAL-USUL.json"
WIB = datetime.timezone(datetime.timedelta(hours=7), "WIB")
EXT = {".png", ".jpg", ".jpeg", ".webp", ".mp4"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


POLA_VONIS_SKIPPER = re.compile(
    r"Skipper\s+(\d{4}-\d{2}-\d{2})\s+(\d{1,2})[:.](\d{2})")
POLA_PRATINJAU = re.compile(r"pratinjau|mockup", re.I)
LEVEL = ["world", "region", "tactical", "war", "micro", "panel", "still",
         "background", "transisi", "lainnya"]


def waktu_vonis_skipper(teks):
    """Datetime WIB vonis Skipper yang dikutip atestasi, atau None."""
    m = POLA_VONIS_SKIPPER.search(teks or "")
    if not m:
        return None
    return datetime.datetime.fromisoformat(
        f"{m.group(1)}T{int(m.group(2)):02d}:{m.group(3)}:00+07:00")


def tanda_pratinjau(aset):
    """Alasan aset adalah keluaran pratinjau/mockup, atau None."""
    if POLA_PRATINJAU.search(aset.name):
        return "nama file pratinjau/mockup"
    if aset.suffix.lower() == ".png":
        try:
            from PIL import Image
            with Image.open(aset) as im:
                if "PRATINJAU" in str(im.info.get("atlas_status", "")):
                    return "metadata atlas_status PRATINJAU"
        except Exception:
            pass
    return None


def kunci_relevan(level):
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    out = []
    for k in data["kunci"]:
        if "*" in k["level"] or level in k["level"]:
            k = dict(k)
            k["_dt"] = datetime.datetime.fromisoformat(k["waktu"])
            out.append(k)
    return sorted(out, key=lambda k: k["_dt"])


def manifest_path(aset):
    """Manifest di folder aset; naik ke induk bila tidak ada di folder."""
    d = aset.resolve().parent
    for cand in [d, d.parent]:
        if (cand / MANIFEST_NAME).exists():
            return cand / MANIFEST_NAME
    return d / MANIFEST_NAME


def load_manifest(mp):
    if mp.exists():
        return json.loads(mp.read_text(encoding="utf-8"))
    return {"_status": "Manifest asal-usul aset (gate cek_aset_basi.py, "
            "vonis Skipper 2026-12-23 13:56). Aset tanpa entri di sini "
            "= basi, ditolak gate.", "aset": {}}


def entri_untuk(aset, mp, manifest):
    try:
        rel = str(aset.resolve().relative_to(mp.parent.resolve()))
    except ValueError:
        rel = aset.name
    return rel, manifest.get("aset", {}).get(rel)


def load_acuan():
    return json.loads(ACUAN.read_text(encoding="utf-8"))


def masalah_ditarik(aset):
    """File ditarik dari acuan (sheet lama dll) ditolak selalu."""
    try:
        data = load_acuan()
    except Exception:
        return []
    digest = sha256(aset)
    for d in data.get("ditarik", []):
        if aset.name == d["file"] or digest == d["sha256"]:
            return [f"{aset.name}: DITARIK dari acuan terkunci — "
                    f"{d['alasan']}"]
    return []


def median_tan_dan_sepia(aset):
    """(ukuran, median tan parchment, fraksi piksel outline sepia)."""
    from PIL import Image
    with Image.open(aset) as im:
        ukuran = im.size
        kecil = im.convert("RGB").resize((960, 540))
    px = list(kecil.getdata())
    tan = [q for q in px if q[0] > q[1] > q[2]
           and 8 <= q[0] - q[1] <= 45 and 30 <= q[1] - q[2] <= 85
           and sum(q) / 3.0 > 175]
    if len(tan) < 5000:
        return ukuran, None, 0.0
    med = tuple(sorted(q[c] for q in tan)[len(tan) // 2]
                for c in range(3))
    sepia = sum(1 for q in px if abs(q[0] - 84) < 35
                and abs(q[1] - 64) < 30 and abs(q[2] - 42) < 30)
    return ukuran, med, sepia / len(px)


def masalah_acuan(aset, level):
    """Frame peta wajib cocok ciri acuan terkunci levelnya."""
    data = load_acuan()
    entri = data["level"].get(level)
    if entri is None:
        return []
    masalah = masalah_ditarik(aset)
    try:
        ukuran, med, sepia = median_tan_dan_sepia(aset)
    except Exception as e:
        return masalah + [f"{aset.name}: ACUAN TIDAK TERBACA sebagai "
                          f"frame {level} ({e}); frame peta wajib "
                          f"gambar 1920x1080 cocok ciri acuan "
                          f"{entri['file']}"]
    if list(ukuran) != data["ukuran_frame"]:
        masalah.append(
            f"{aset.name}: ukuran {ukuran} bukan frame peta "
            f"{tuple(data['ukuran_frame'])} — sheet/komposit bukan "
            f"acuan dan bukan frame produksi level {level}")
    target, tol = entri["target_median_tan"], data["toleransi_median_tan"]
    if med is None or not all(abs(med[i] - target[i]) <= tol[i]
                              for i in range(3)):
        masalah.append(
            f"{aset.name}: median tan {med} di luar toleransi acuan "
            f"terkunci {level} target {tuple(target)} +-{tuple(tol)} "
            f"({entri['file']}); grading tidak cocok acuan")
    ambang = entri.get("sepia_outline_frac_min")
    if ambang and sepia < ambang:
        masalah.append(
            f"{aset.name}: outline pantai sepia world hanya "
            f"{sepia:.4f} < {ambang} — ciri touchup D (outline "
            f"terpisah dari fill olive) tidak terbukti")
    return masalah


def cmd_acuan(args):
    data = load_acuan()
    masalah = []
    if args.verifikasi_manifest:
        for level, e in data["level"].items():
            f = pathlib.Path(e["path"]).expanduser()
            if not f.exists():
                masalah.append(f"{level}: acuan {e['path']} tidak ada")
            elif sha256(f) != e["sha256"]:
                masalah.append(f"{level}: sha256 acuan {e['file']} "
                               f"berubah dari manifest")
            else:
                masalah += masalah_acuan(f, level)
    for nama in args.aset:
        masalah += masalah_acuan(pathlib.Path(nama), args.level)
    if masalah:
        print("GATE ACUAN TERKUNCI MENOLAK:")
        print("\n".join("- " + m for m in masalah))
        return 1
    print("OK: cocok manifest acuan terkunci "
          "(tools/acuan-terkunci.json).")
    return 0


def cmd_catat(args):
    versi = sha256(ATURAN_AKTIF)[:16] if ATURAN_AKTIF.exists() else None
    cfg_hash = sha256(args.config)[:16] if args.config else None
    for nama in args.aset:
        aset = pathlib.Path(nama)
        if not aset.exists():
            print(f"GAGAL catat: {nama} tidak ada")
            return 1
        mp = manifest_path(aset)
        manifest = load_manifest(mp)
        rel, _ = entri_untuk(aset, mp, manifest)
        alasan = tanda_pratinjau(aset)
        if alasan:
            print(f"GAGAL catat: {nama} keluaran pratinjau/mockup "
                  f"({alasan}) tidak boleh dicatat sebagai aset produksi")
            return 1
        if args.terverifikasi and not waktu_vonis_skipper(
                args.terverifikasi):
            print("GAGAL catat: --terverifikasi wajib mengutip vonis "
                  "Skipper bertanggal-jam ('Skipper YYYY-MM-DD HH:MM "
                  "...'); atestasi pihak lain tidak membebaskan aset")
            return 1
        waktu = datetime.datetime.fromisoformat(args.waktu)
        if waktu.tzinfo is None:
            print("GAGAL catat: --waktu wajib berzona waktu (+07:00)")
            return 1
        manifest.setdefault("aset", {})[rel] = {
            "sha256": sha256(aset),
            "waktu_render": waktu.isoformat(timespec="seconds"),
            "level": args.level,
            "config_hash": cfg_hash,
            "versi_aturan": versi,
            "terverifikasi": args.terverifikasi,
            "waktu_vonis": (waktu_vonis_skipper(args.terverifikasi)
                            .isoformat(timespec="seconds")
                            if args.terverifikasi else None),
        }
        mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1),
                      encoding="utf-8")
        print(f"tercatat {rel} level={args.level} "
              f"render={waktu.isoformat(timespec='seconds')} -> {mp}")
    return 0


def periksa(aset):
    """Return daftar masalah; kosong = lolos."""
    aset = pathlib.Path(aset)
    if not aset.exists():
        return [f"{aset}: file tidak ada"]
    alasan = tanda_pratinjau(aset)
    if alasan:
        return [f"{aset.name}: keluaran PRATINJAU/MOCKUP ({alasan}) — "
                f"bukan aset final, ditolak sebagai input"]
    mp = manifest_path(aset)
    manifest = load_manifest(mp)
    rel, entri = entri_untuk(aset, mp, manifest)
    if entri is None:
        return [f"{rel}: ASAL-USUL TIDAK TERCATAT di {mp} — basi sampai "
                f"dirender ulang/diverifikasi visual lalu dicatat "
                f"(cek_aset_basi.py catat)"]
    masalah = []
    if entri.get("sha256") != sha256(aset):
        masalah.append(f"{rel}: sha256 berubah tanpa catat ulang — "
                       f"asal-usul tidak lagi membuktikan file ini")
    level = entri.get("level", "lainnya")
    try:
        render = datetime.datetime.fromisoformat(entri["waktu_render"])
    except (KeyError, ValueError):
        return masalah + [f"{rel}: waktu_render tidak tercatat/rusak — basi"]
    if level not in LEVEL:
        masalah.append(f"{rel}: level '{level}' tidak dikenal")
    if level in ("world", "region", "tactical", "war", "micro"):
        masalah += masalah_acuan(aset, level)
    vonis = waktu_vonis_skipper(entri.get("terverifikasi"))
    for k in kunci_relevan(level):
        if render >= k["_dt"]:
            continue
        if vonis is not None and k["_dt"] <= vonis:
            continue  # atestasi Skipper sesudah kunci ini
        catatan = ""
        if entri.get("terverifikasi") and vonis is None:
            catatan = (" (atestasi tanpa vonis Skipper bertanggal-jam "
                       "tidak membebaskan)")
        elif vonis is not None:
            catatan = (f" (atestasi Skipper {vonis.isoformat()} lebih tua "
                       f"dari kunci ini)")
        masalah.append(
            f"{rel}: BASI — dirender {entri['waktu_render']} sebelum "
            f"kunci '{k['id']}' {k['waktu']} ({k['aturan']}){catatan}. "
            f"Render ulang dari config/aturan aktif; placeholder "
            f"tidak terkecuali")
    return masalah


def cmd_cek(args):
    masalah = []
    for nama in args.aset:
        masalah += periksa(nama)
    if masalah:
        print("GATE ASET BASI MENOLAK:")
        print("\n".join("- " + m for m in masalah))
        return 1
    print(f"OK: {len(args.aset)} aset tercatat dan tidak lebih tua dari "
          f"kunci relevan terakhir.")
    return 0


def cmd_pindai(args):
    basi, segar = [], 0
    for folder in args.folder:
        for path in sorted(pathlib.Path(folder).rglob("*")):
            if {"cache", "__pycache__", "terrarium", "perf-base"} \
                    & set(path.parts):
                continue  # tile data/cache render, bukan aset visual
                # yang dipakai ulang sebagai frame/placeholder
            if path.suffix.lower() in EXT and path.is_file():
                m = periksa(path)
                if m:
                    basi += m
                else:
                    segar += 1
    if basi:
        print(f"ASET BASI/TIDAK TERCATAT ({len(basi)} temuan, "
              f"{segar} aset lolos):")
        print("\n".join("- " + m for m in basi))
        return 1
    print(f"OK: {segar} aset lolos, tidak ada yang basi.")
    return 0


def cmd_checklist(args):
    """Checklist diff pra-tampil dari tabel aturan aktif ATURAN-AKTIF."""
    baris = ATURAN_AKTIF.read_text(encoding="utf-8").splitlines()
    topik, dalam_tabel = [], False
    for line in baris:
        if line.startswith("## Aturan aktif per topik"):
            dalam_tabel = True
            continue
        if dalam_tabel and line.startswith("## "):
            break
        if dalam_tabel and line.startswith("|") and "---" not in line:
            sel = [s.strip() for s in line.strip("|").split("|")]
            if sel and sel[0] and sel[0] != "Topik":
                topik.append((sel[0], sel[1][:110] if len(sel) > 1 else ""))
    print("# Checklist diff pra-tampil ke Skipper "
          "(wajib dilampirkan tiap penyerahan visual)")
    print()
    print("- [ ] Gate aset: `python3 tools/cek_aset_basi.py cek <aset...>` "
          "lolos (exit 0) — tidak ada aset basi/tidak tercatat, "
          "placeholder termasuk")
    print("- [ ] Gate aturan: `python3 tools/cek_aturan_aktif.py` lolos")
    print("- [ ] Gate acuan tunggal: `python3 tools/cek_aset_basi.py "
          "acuan --verifikasi-manifest` lolos dan tiap frame peta "
          "`acuan --level <level> <frame>` cocok ciri "
          "tools/acuan-terkunci.json; sheet lama ditarik tidak "
          "ditunjuk sebagai acuan")
    for nama, ringkas in topik:
        print(f"- [ ] {nama}: {ringkas}")
    print()
    print("Satu baris tidak terperiksa = hasil TIDAK boleh diklaim siap; "
          "sebut baris itu sebagai belum terperiksa di laporan.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("catat")
    c.add_argument("--level", required=True, choices=LEVEL)
    c.add_argument("--config")
    c.add_argument("--waktu", required=True,
                   help="ISO waktu render berzona (+07:00); WAJIB, mtime "
                        "file tidak dipakai")
    c.add_argument("--terverifikasi",
                   help="vonis Skipper 'Skipper YYYY-MM-DD HH:MM ...' atas "
                        "aset lama; hanya membebaskan dari kunci yang sudah "
                        "ada saat vonis itu")
    c.add_argument("aset", nargs="+")
    c.set_defaults(fn=cmd_catat)
    for nama, fn in [("cek", cmd_cek), ("pindai", cmd_pindai)]:
        s = sub.add_parser(nama)
        s.add_argument("aset" if nama == "cek" else "folder", nargs="+")
        s.set_defaults(fn=fn)
    a = sub.add_parser("acuan")
    a.add_argument("--level", choices=LEVEL)
    a.add_argument("--verifikasi-manifest", action="store_true")
    a.add_argument("aset", nargs="*")
    a.set_defaults(fn=cmd_acuan)
    s = sub.add_parser("checklist")
    s.set_defaults(fn=cmd_checklist)
    args = p.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
