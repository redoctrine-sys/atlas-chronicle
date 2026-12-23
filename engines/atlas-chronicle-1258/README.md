# Atlas Chronicle episode 2 — scaffold 1258 (Baghdad)

Status 2026-12-21: **naskah Baghdad TERKUNCI v1.0 15:47 WIB** (423 baris VO), produksi jalan tanpa menunggu retensi atas perintah Skipper "Gausah. Kita buat aja baghdad". Region 2000 + tactical 1000 terkunci 22:13; lima level terkunci 2026-12-22 23:09 (world/region2000/tactical1000 apply region/war350/micro20 + blok pasukan skala 0,70, Skipper 2026-12-23 10:33/10:34). Scaffold data/shot plan belum diisi — jangan isi fakta karangan; isi dari naskah terkunci + shot plan yang divonis. Template di sini
sengaja kosong/TODO supaya tidak ada fakta karangan yang terlihat resmi.

## Isi

- `episode-1258.yaml` — kontrak episode (template, field TODO).
- `engine-block/configs/blok01.json` … `blok24.json` — template 24 blok.
  Gate sejak lahir **fail**: `landscape_gate`, `fullscreen_gate`,
  `subtitle_gate` (juga legend/still-subject) — bukan warisan `warn` ep1.
  `snapshot_year: null`, `expected_shots: 0`, kota/pihak kosong = belum diisi,
  bukan nilai sah untuk render.
- `engine-block/configs/episode_audio_1258.json` — template audio perakit
  (`targets.subtitle_gate: "fail"`, BGM/SFX kosong).
- `engine-block/data/` — kosong ber-README: rumah data gate ep2
  (shield-kinds, label-deny-list, overrides) yang dibuat baru untuk ep2.
- `data/` — kosong ber-README: data episode lain (dibuat baru per episode).
- `data-shot/` — kosong ber-README: data-shot per blok ep2.

Engine bersama tetap `engines/atlas-chronicle-1204/engine-block/`
(`block_engine.py`, `tools/`); yang per-episode adalah config/data di sini.
Jangan menimpa config ep1 untuk ep2 — itu merusak reproduksi ep1.

## Perintah (sesudah data ep2 ada)

```
# preflight ep2 (namespace default episode 2 = folder ini)
python engines/atlas-chronicle-1204/engine-block/tools/preflight.py \
  --assets <pohon aset ep2> --episode 2
# eksplisit setara: --episode-dir engines/atlas-chronicle-1258

# rakit episode (default tetap ep1; ep2 wajib sebut config-nya)
python engines/atlas-chronicle-1204/engine-block/tools/assemble_full_episode.py \
  --episode 2 --assets <...> --render-dir <...> --out <...>
# (--episode 2 memilih episode_audio_1258.json di folder ini; --config menang)

# pohon aset ep2
python engines/atlas-chronicle-1204/engine-block/tools/build_asset_tree.py \
  --episode-dir engines/atlas-chronicle-1258 --pack <paket ep2> \
  --clio <cliopatria> --dest <kosong>
```

Field gate ep2 (`teks_selingan`, `quote`, `sumber_quote`/`teks_selingan_sumber`, `judul_babak`, `jeda_napas_dtk`,
`panel_kata_kunci`, `panel_start_dtk`, `panel_kata_kunci_dtk`,
`kontak_selesai_dtk`, `aksi_cerita`, `alasan_jeda_still`) didokumentasikan
satu tempat di skill `atlas-chronicle-engine` §"Field gate episode 2+".
