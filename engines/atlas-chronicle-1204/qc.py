#!/usr/bin/env python3
"""qc.py — runner gate satu pintu Atlas Chronicle (audit Duet 2026-12-15).

Menjalankan cek yang bisa jalan atas data produksi sekarang dan melaporkan
yang gagal dengan jujur. Exit nonzero bila ada GAGAL. Tidak ada false pass:
0 baris terbaca = GAGAL.

Pakai:
  python3 qc.py semua [--shot-plan shot_plan.json] [--naskah naskah.md]
                      [--manifest vo-manifest.json --vo-dir vo/]
"""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
GAGAL = []


def lapor(status, teks):
    print(f"[{status}] {teks}")
    if status == "GAGAL":
        GAGAL.append(teks)


def cek_shot_plan(path):
    d = json.load(open(path, encoding="utf-8"))
    blok, baris = d.get("blok", []), d.get("baris", [])
    shots = [s for b in blok for s in b.get("shots", [])]
    if len(shots) == len(baris) and shots:
        lapor("LOLOS", f"shot_plan: {len(shots)} shot = {len(baris)} baris, {len(blok)} blok")
    else:
        lapor("GAGAL", f"shot_plan: shot {len(shots)} != baris {len(baris)}")
    offs = [s.get("offset_global_dtk") for s in shots]
    if all(isinstance(o, (int, float)) for o in offs) and offs == sorted(offs):
        total = d.get("total_durasi_dtk")
        lapor("LOLOS", f"offset monoton naik; total_durasi_dtk={total}")
    else:
        lapor("GAGAL", "offset_global_dtk tidak monoton / hilang")
    tanpa_vo = [s["kode"] for s in shots if not (s.get("vo") or {}).get("file")]
    lapor("LOLOS" if not tanpa_vo else "GAGAL",
          f"VO terpasang {len(shots) - len(tanpa_vo)}/{len(shots)}" +
          (f"; tanpa VO: {tanpa_vo[:8]}" if tanpa_vo else ""))


def baca_config():
    """episode-1204.yaml = kontrak config episode (audit Duet): panel,
    loudness, jeda dibaca dari sini, bukan angka hardcoded di qc.py."""
    p = os.path.join(ROOT, "episode-1204.yaml")
    try:
        import yaml
        return yaml.safe_load(open(p, encoding="utf-8"))
    except ImportError:
        lapor("GAGAL", "episode-1204.yaml: PyYAML tidak ada, config tidak terbaca")
        return {}


def cek_config_dan_format(shot_plan_path):
    cfg = baca_config()
    panel_cfg = cfg.get("panel_still", {})
    audio = cfg.get("audio", {})
    vo = audio.get("vo", {})
    ukuran = panel_cfg.get("ukuran_px")
    if ukuran == [560, 315] and panel_cfg.get("posisi") == "bawah-kiri":
        lapor("LOLOS", "episode-1204.yaml panel_still 560x315 bawah-kiri (terkunci Skipper)")
    else:
        lapor("GAGAL", f"episode-1204.yaml panel_still={panel_cfg} != 560x315 bawah-kiri")
    if audio.get("loudness_lufs") == -16.0 and audio.get("true_peak_maks_dbtp") == -1.0 \
            and audio.get("satu_gain_episode") is True:
        lapor("LOLOS", "episode-1204.yaml loudness -16 LUFS, TP maks -1.0, satu gain episode")
    else:
        lapor("GAGAL", f"episode-1204.yaml audio loudness/TP/gain menyimpang: {audio}")
    jeda = {vo.get("jeda_antar_baris_dtk"), vo.get("jeda_napas_dtk")}
    d = json.load(open(shot_plan_path, encoding="utf-8"))
    jeda_plan = {s.get("jeda_sesudah_dtk") for s in d.get("baris", [])}
    if jeda == {0.4, 1.2} and jeda_plan <= jeda:
        lapor("LOLOS", f"jeda config {sorted(jeda)} = jeda shot_plan {sorted(jeda_plan)}")
    else:
        lapor("GAGAL", f"jeda config {jeda} vs shot_plan {jeda_plan}")
    p = os.path.join(ROOT, "format", "v6.5.json")
    fmt = json.load(open(p, encoding="utf-8"))
    panel = fmt.get("panel_still", {})
    if panel.get("ukuran_px") == ukuran and panel.get("posisi") == panel_cfg.get("posisi"):
        lapor("LOLOS", "format/v6.5.json panel_still cocok episode-1204.yaml")
    else:
        lapor("GAGAL", f"format/v6.5.json panel_still={panel} != config {panel_cfg}")
    pk = fmt.get("panel_kolase", {}).get("panel_still_kanonik", {})
    if pk.get("wh") == ukuran:
        lapor("LOLOS", "format/v6.5.json panel_kolase.panel_still_kanonik cocok config")
    else:
        lapor("GAGAL", f"format/v6.5.json panel_kolase wh={pk.get('wh')} != config {ukuran}")


def jalankan(nama, cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    ekor = (r.stdout + r.stderr).strip().splitlines()
    lapor("LOLOS" if r.returncode == 0 else "GAGAL",
          f"{nama}: exit {r.returncode}" + (f" — {ekor[-1][:160]}" if ekor else ""))
    return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("perintah", choices=["semua"], nargs="?", default="semua")
    ap.add_argument("--shot-plan", default=os.path.join(ROOT, "shot_plan.json"))
    ap.add_argument("--naskah")
    ap.add_argument("--manifest")
    ap.add_argument("--vo-dir")
    a = ap.parse_args()

    cek_config_dan_format(a.shot_plan)
    cek_shot_plan(a.shot_plan)
    jalankan("rencana_cek (adapter blok/baris)",
             [sys.executable, os.path.join(REPO, "skills/story-and-shots/scripts/rencana_cek.py"),
              "lint", a.shot_plan])
    if a.naskah:
        jalankan("naskah_cek lint",
                 [sys.executable, os.path.join(REPO, "skills/script-forge/scripts/naskah_cek.py"),
                  "lint", a.naskah])
    else:
        lapor("MENUNGGU", "naskah_cek: beri --naskah <berkas> (naskah terkunci tidak ada di repo ini)")
    if a.manifest and a.vo_dir:
        jalankan("gvo_cek",
                 [sys.executable, os.path.join(REPO, "skills/produksi-vo/scripts/gvo_cek.py"),
                  "--manifest", a.manifest, "--vo-dir", a.vo_dir])
    else:
        lapor("MENUNGGU", "gvo_cek: beri --manifest + --vo-dir (VO fisik tidak ada di repo ini)")

    print(f"\nQC: {'GAGAL ' + str(len(GAGAL)) + ' butir' if GAGAL else 'LOLOS'}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
