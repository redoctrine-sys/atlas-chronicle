#!/usr/bin/env python3
"""Rakit tirai PRE FALL + pengumum ke render S1 final, lalu mix final.

Urutan terkunci: V012 -> tirai 4,0 dtk (tanpa VO) -> napas 0,25 ->
pengumum PRE-FALL.wav -> jeda dramatis 1,2 dtk (dari akhir bicara
pengumum ke onset V013) -> V013. Visual selama pengumum+jeda: peta
dunia awal SH013 (statis, drift 0) yang kembali tampil dan menetap.
Mix: mix_final.py episode-mode, BGM p01+p02 penempatan episode (offset
tirai -4,0 p02 kini nyata), SFX slap/wash/pin/rewind/zoom/whoosh tirai,
gain aman -18..-14 dB, variasi pitch per slap. Status FINAL bila gerbang aset lolos.
"""
import copy
import json
import subprocess
from pathlib import Path

BASE = Path("../..")
UJI = BASE / "segmen-01/final-v36"
FPS = 30
TIRAI = BASE / "tirai-fase/tirai-pre-fall-v3-4dtk.mp4"
PENGUMUM = BASE / "vo-pengumum-fase/PRE-FALL.wav"
PENGUMUM_DUR = 4.271
PENGUMUM_AKHIR_BICARA = 4.159
NAPAS = 0.25
JEDA_DRAMATIS = 1.2
V013_ONSET = 0.085


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    plan = json.loads((UJI / "shot-plan-segmen-01-final-v36.json")
                      .read_text())
    sh013 = [s for s in plan["shots"] if s["baris"] == ["V013"]][0]
    t_sisip = sh013["t_mulai_s"]
    # blok sisipan: tirai 4,0 + napas + pengumum + jeda s.d. onset V013
    blok = 4.0 + NAPAS + PENGUMUM_AKHIR_BICARA + JEDA_DRAMATIS - V013_ONSET
    print("t_sisip", t_sisip, "blok", round(blok, 3))
    render = UJI / "render/segmen-01-final-v36.mp4"
    vo_wav = UJI / "render/segmen-01-final-v36_vo.wav"

    # --- video: [0,t_sisip) + tirai + peta SH013 (pengumum) + [t_sisip,..)
    dur_peta = blok - 4.0
    run(["ffmpeg", "-y", "-v", "error", "-i", render,
         "-vf", f"trim=0:{t_sisip},setpts=PTS-STARTPTS",
         "-af", f"atrim=0:{t_sisip},asetpts=PTS-STARTPTS",
         "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
         "-c:a", "aac", UJI / "render/bagian-a.mp4"])
    # Visual pengumum: frame peta SH013 TANPA subtitle V013 (bug rakitan
    # ditangkap Opus 17:30) — band subtitle digambar ulang kosong, lalu
    # cue pengumum digambar selama ia berbicara.
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(t_sisip + 1.0),
         "-i", render, "-frames:v", "1",
         UJI / "render/frame-peta-sh013.png"])
    import sys
    sys.path.insert(0, "../../segmen-01/final-v36/builder-beku")
    from PIL import Image
    import collage
    dasar = Image.open(UJI / "render/frame-peta-sh013.png").convert("RGBA")
    bersih = dasar.copy()
    collage.bottom(bersih)
    bersih.convert("RGB").save(UJI / "render/peta-pengumum-bersih.png")
    berteks = dasar.copy()
    collage.bottom(berteks, "Before the fall, the old world",
                   "still held its breath.")
    berteks.convert("RGB").save(UJI / "render/peta-pengumum-teks.png")
    t_teks_mulai = NAPAS + 0.097
    t_teks_selesai = NAPAS + PENGUMUM_AKHIR_BICARA
    run(["ffmpeg", "-y", "-v", "error",
         "-loop", "1", "-t", str(t_teks_mulai), "-i",
         UJI / "render/peta-pengumum-bersih.png",
         "-loop", "1", "-t", str(t_teks_selesai - t_teks_mulai), "-i",
         UJI / "render/peta-pengumum-teks.png",
         "-loop", "1", "-t", str(dur_peta - t_teks_selesai), "-i",
         UJI / "render/peta-pengumum-bersih.png",
         "-filter_complex",
         "[0:v][1:v][2:v]concat=n=3:v=1:a=0,fps=30,format=yuv420p[v]",
         "-map", "[v]", "-c:v", "libx264", "-crf", "16",
         "-preset", "veryfast", UJI / "render/bagian-peta-pengumum.mp4"])
    run(["ffmpeg", "-y", "-v", "error", "-i", render,
         "-vf", f"trim={t_sisip},setpts=PTS-STARTPTS",
         "-af", f"atrim={t_sisip},asetpts=PTS-STARTPTS",
         "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
         "-c:a", "aac", UJI / "render/bagian-b.mp4"])
    # tirai: samakan 1280x720/30fps, audio hening
    run(["ffmpeg", "-y", "-v", "error", "-i", TIRAI,
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", "scale=1280:720,fps=30,format=yuv420p", "-t", "4.0",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16",
         "-preset", "veryfast", "-c:a", "aac", "-shortest",
         UJI / "render/tirai-pre-fall-uji.mp4"])
    # audio pengumum di atas peta: napas + pengumum + hening
    run(["ffmpeg", "-y", "-v", "error", "-i",
         UJI / "render/bagian-peta-pengumum.mp4", "-i", PENGUMUM,
         "-filter_complex",
         f"[1:a]aresample=48000,adelay={int(NAPAS*1000)}|{int(NAPAS*1000)},"
         f"apad=whole_dur={dur_peta}[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
         "-t", str(dur_peta), UJI / "render/pengumum-uji.mp4"])
    daftar = UJI / "render/concat-uji.txt"
    daftar.write_text("".join(
        f"file '{UJI}/render/{n}'\n" for n in
        ["bagian-a.mp4", "tirai-pre-fall-uji.mp4", "pengumum-uji.mp4",
         "bagian-b.mp4"]))
    rakit = UJI / "segmen-01-final-v36-tirai.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", daftar, "-c:v", "libx264", "-crf", "16", "-preset",
         "veryfast", "-c:a", "aac", rakit])

    # --- VO wav dengan sisipan pengumum (untuk mix_final)
    vo_rakit = UJI / "render/vo-final-v36-tirai.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", vo_wav, "-i", PENGUMUM,
         "-filter_complex",
         f"[0:a]atrim=0:{t_sisip},asetpts=PTS-STARTPTS[a];"
         f"[1:a]aresample=48000,adelay={int((4.0+NAPAS)*1000)}|"
         f"{int((4.0+NAPAS)*1000)},apad=whole_dur={blok}[b];"
         f"[0:a]atrim={t_sisip},asetpts=PTS-STARTPTS[c];"
         "[a][b][c]concat=n=3:v=0:a=1[out]",
         "-map", "[out]", "-c:a", "pcm_s16le", vo_rakit])

    # --- SRT bergeser + cue pengumum
    def ts(s):
        return (f"{int(s//3600):02d}:{int(s%3600//60):02d}:"
                f"{s%60:06.3f}").replace(".", ",")
    cues = []
    for sh in plan["shots"]:
        for c in sh["subtitle"]["cues"]:
            geser = blok if c["mulai_s"] >= t_sisip else 0.0
            cues.append((c["mulai_s"] + geser, c["selesai_s"] + geser,
                         c["teks"]))
    cues.append((t_sisip + 4.0 + NAPAS + 0.097,
                 t_sisip + 4.0 + NAPAS + PENGUMUM_AKHIR_BICARA,
                 ["Before the fall, the old world",
                  "still held its breath."]))
    cues.sort()
    srt = UJI / "s1-final-v36-bersuara.srt"
    srt.write_text("\n".join(
        f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(t) + "\n"
        for i, (a, b, t) in enumerate(cues, 1)))

    # --- JSON mix: vo-manifest, BGM p01+p02, SFX
    baris = []
    for sh in plan["shots"]:
        geser = blok if sh["t_mulai_s"] >= t_sisip else 0.0
        baris.append({"baris": sh["baris"][0],
                      "t_mulai_s": round(sh["t_mulai_s"] + geser, 3),
                      "durasi_s": round(sh["t_selesai_s"]
                                        - sh["t_mulai_s"], 3)})
    (UJI / "vo-manifest-final.json").write_text(json.dumps(
        {"baris": baris,
         "catatan": "S1 final v3.6 + tirai PRE FALL/pengumum sisipan "
                    f"{blok:.3f} dtk sebelum V013"},
        indent=1, ensure_ascii=False))
    bgm = json.loads((BASE / "audio-final/bgm-penempatan-episode.json")
                     .read_text())
    penempatan = []
    for p in bgm["penempatan"][:2]:
        q = copy.deepcopy(p)
        if q["id"].startswith("p01"):
            q["mulai"]["offset_s"] = 0.0
            q["catatan"] = "final S1: tanpa tirai Prolog, mulai V001"
        if q["id"].startswith("p02"):
            # uji S1 saja: p02 episode berakhir V051 (S2), jepit ke akhir S1
            q["selesai"] = {"baris": "V026", "tepi": "akhir",
                            "offset_s": 0.0}
            q["catatan"] = "final S1: selesai dijepit akhir V026"
        penempatan.append(q)
    (UJI / "bgm-penempatan-final.json").write_text(json.dumps(
        {"skema": "bgm-penempatan/1", "cakupan": "S1 final v3.6",
         "placeholder": False, "trek": bgm["trek"],
         "penempatan": penempatan}, indent=1, ensure_ascii=False))

    sfx_src = json.loads((BASE / "audio-final/sfx_cues.json").read_text())
    # aset 48k dari paket nonton (salinan resample tercatat)
    aset48 = json.loads((BASE / "paket-nonton-s1-s3-20261212/"
                         "sfx-cues-segmen-01.json").read_text())["aset"]
    PITCH = [-0.35, 0.0, 0.30, -0.20, 0.45, -0.50, 0.15]
    GAIN = [-15, -16, -14, -16, -15, -17, -16]
    cues_sfx, n = [], 0

    def frame(t):
        return int(round(t * FPS))

    def geser_t(t):
        return t + (blok if t >= t_sisip else 0.0)

    for sh in plan["shots"]:
        mt = sh["mt"]
        if mt.get("sfx_popup"):
            masuk = (sh["event"]["panel"]["masuk_s_aktual"]
                     if sh.get("event") else sh["t_mulai_s"])
            cues_sfx.append({
                "id": f"{sh['id']}-slap", "frame": frame(geser_t(masuk)),
                "aset": "slap-panel", "gain_db": GAIN[n % len(GAIN)],
                "pitch_semitones": PITCH[n % len(PITCH)],
                "jangkar": f"panel {sh['baris'][0]} masuk"})
            n += 1
        wash_list = mt.get("wash") if isinstance(mt.get("wash"), list) else ([mt["wash"]] if mt.get("wash") else [])
        for wi, w in enumerate(wash_list):
            cues_sfx.append({
                "id": f"{sh['id']}-wash{wi if len(wash_list)>1 else ''}",
                "frame": frame(geser_t(w["mulai_s"])),
                "aset": "wash-sapu", "gain_db": -18,
                "pitch_semitones": 0.0,
                "jangkar": f"wash {w.get('slug')} menyapu "
                           f"{sh['baris'][0]}"})
    cues_sfx += [
        {"id": "k03-pin", "frame": 150, "aset": "pin-konstantinopel",
         "gain_db": -16, "pitch_semitones": 0.0,
         "jangkar": "pin jangkar Konstantinopel pertama"},
        {"id": "tirai-masuk", "frame": frame(t_sisip),
         "aset": "whoosh-tirai-masuk", "gain_db": -16,
         "pitch_semitones": 0.0, "jangkar": "tirai PRE FALL masuk"},
        {"id": "tirai-keluar", "frame": frame(t_sisip + 3.5),
         "aset": "whoosh-tirai-keluar", "gain_db": -18,
         "pitch_semitones": 0.0, "jangkar": "tirai PRE FALL keluar"},
        {"id": "k05-rewind", "frame": frame(t_sisip + blok),
         "aset": "rewind-1198", "gain_db": -14,
         "pitch_semitones": 0.0, "jangkar": "V013 putar balik ke 1198"},
    ]
    for sid in ("SH004", "SH012"):
        sh = [x for x in plan["shots"] if x["id"] == sid][0]
        cues_sfx.append({
            "id": f"{sid}-zoom", "frame": frame(geser_t(sh["t_mulai_s"])),
            "aset": "zoom-peta", "gain_db": -18, "pitch_semitones": 0.0,
            "jangkar": f"zoom keluar ke dunia {sh['baris'][0]}"})
    cues_sfx.sort(key=lambda c: c["frame"])
    aset = {}
    for nama in sorted({c["aset"] for c in cues_sfx}):
        aset[nama] = aset48.get(nama) or sfx_src["aset"][nama]
        salinan48 = UJI / "aset48" / f"{nama}.wav"
        if salinan48.exists():
            # salinan resample 48k tercatat; metadata lisensi tetap asli
            import hashlib
            aset[nama] = dict(
                aset[nama], berkas=str(salinan48),
                sha256=hashlib.sha256(salinan48.read_bytes()).hexdigest(),
                catatan="resample 44100->48000 lokal; sha256 asli "
                        + aset[nama].get("sha256", ""))
    (UJI / "sfx-cues-final.json").write_text(json.dumps(
        {"skema": "sfx-cues/1", "fps": FPS, "placeholder": False,
         "catatan": "S1 final v3.6: cue dari plan final + tirai "
                    "PRE FALL; gain -18..-14 dB; pitch bervariasi.",
         "aset": aset, "cues": cues_sfx}, indent=1, ensure_ascii=False))
    print("sfx cues", len(cues_sfx), "aset", sorted(aset))

    # --- mix final
    keluar = UJI / "s1-final-v36-bersuara.mp4"
    run(["python3",
         "../../../../skills/"
         "assembly-and-delivery/scripts/mix_final.py",
         "--vo", vo_rakit, "--video", rakit, "--out", keluar,
         "--bgm", UJI / "bgm-penempatan-final.json",
         "--sfx", UJI / "sfx-cues-final.json",
         "--vo-manifest", UJI / "vo-manifest-final.json",
         "--vo-ref-lufs", "-17.2",
         "--stems-dir", UJI / "stems-final",
         "--manifest", UJI / "s1-final-v36-bersuara.manifest.json"])
    print("SELESAI", keluar)


if __name__ == "__main__":
    main()
