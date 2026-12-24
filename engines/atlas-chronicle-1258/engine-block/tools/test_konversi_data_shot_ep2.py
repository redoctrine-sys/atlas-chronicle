#!/usr/bin/env python3
"""Tes anti-revert konversi_data_shot_ep2 (vonis Skipper 2026-12-23
09:26 banner region+tactical, 11:48 JN4 hening dulu).

Jalankan: python3 -m unittest test_konversi_data_shot_ep2 -v
(dari folder ini) atau python3 test_konversi_data_shot_ep2.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "konversi_data_shot_ep2.py")


def shot(kode, mode, **kw):
    s = {"kode": kode, "mode": mode,
         "cam": {"pusat_lonlat": [44.36, 33.31], "zoom_km": 350},
         "act": [], "visual_utama": "peta", "aksi": "uji",
         "vo_teks_terkunci": "teks " + kode, "pins": [], "shields": []}
    s.update(kw)
    return s


def buat_episode(tmp):
    os.makedirs(os.path.join(tmp, "data-shot"))
    rencana = {
        "blok": "Blok 4 uji", "judul_atas": {}, "sumber": {},
        "aturan_terkunci": {}, "belum_bisa_diisi_dari_dataset": [],
        "shots": [
            # banner war=true gaya lama: tool wajib memaksa false
            shot("B4-05", "war", war={"banner": True}),
            shot("B4-17", "still"),
            shot("JN4", "selingan", jeda_napas_dtk=3,
                 judul_babak="BABAK II", alasan_tanpa_quote="uji"),
        ],
    }
    beat = {"shots": [
        {"kode": k, "offset_estimasi_dtk": 0,
         "durasi_vo_estimasi_dtk": d, "jeda_napas_dtk": None}
        for k, d in (("B4-05", 10.0), ("B4-17", 10.0), ("JN4", 5.0))],
        "ringkasan": {"total_durasi_blok_estimasi_dtk": 28.0}}
    manifest = {"unit": [
        {"id_unit": "u%03d" % i, "id_baris": k, "berkas": k + ".wav",
         "durasi_dtk": d, "jeda_sesudah_rancang": 0.0, "take": 1,
         "suara": {"id": "avocado_v2:MAI_03"}}
        for i, (k, d) in enumerate(
            (("B4-05", 9.0), ("B4-17", 11.0), ("JN4", 6.0)), 1)]}
    for nama, data in (("data-shot/blok04.json", rencana),
                       ("data-shot/beat-map-blok04.json", beat),
                       ("vo-manifest.json", manifest)):
        with open(os.path.join(tmp, nama), "w", encoding="utf8") as f:
            json.dump(data, f)
    return os.path.join(tmp, "vo-manifest.json")


def jalan(tmp, *args):
    return subprocess.run([sys.executable, TOOL, "--episode-dir", tmp,
                           *args], capture_output=True, text=True)


def baca(tmp, nama):
    with open(os.path.join(tmp, nama), encoding="utf8") as f:
        return json.load(f)


class TestKonversiAntiRevert(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.manifest = buat_episode(self.tmp)

    def test_banner_war_dipaksa_false(self):
        r = jalan(self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        eng = baca(self.tmp, "data-shot/blok04.engine.json")
        war = [s for s in eng["shots"] if s.get("war")]
        self.assertTrue(war)
        for s in war:
            self.assertIs(s["war"]["banner"], False)
            self.assertIn("region+tactical", s["war"]["banner_catatan"])
        self.assertNotIn("banner war", " ".join(eng["terbuka"]))

    def test_jn4_hening_dulu_beat_map(self):
        self.assertEqual(jalan(self.tmp).returncode, 0)
        rows = baca(self.tmp, "shot_plan.json")["baris"]
        self.assertEqual(rows[-2]["jeda_sesudah_dtk"], 3.0)
        self.assertEqual(rows[-1]["kode"], "JN4")
        self.assertEqual(rows[-1]["jeda_sesudah_dtk"], 0.0)
        self.assertEqual(rows[-1]["offset_lokal_dtk"], 23.0)

    def test_manifest_vo_nyata_dan_jn4(self):
        r = jalan(self.tmp, "--vo-manifest", self.manifest)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        plan = baca(self.tmp, "shot_plan.json")
        rows = plan["baris"]
        self.assertEqual(plan["total_durasi_dtk"], 29.0)  # 9+11+3+6
        self.assertEqual(rows[-1]["offset_lokal_dtk"], 23.0)
        self.assertEqual(rows[-2]["jeda_sesudah_dtk"], 3.0)
        self.assertEqual(rows[-1]["jeda_sesudah_dtk"], 0.0)
        for row in rows:
            self.assertEqual(row["vo"]["status"],
                             "vo-nyata-manifest-helio")
            self.assertTrue(row["vo"]["file"])

    def test_guard_menolak_timpa_vo_nyata_dan_beda(self):
        self.assertEqual(
            jalan(self.tmp, "--vo-manifest", self.manifest).returncode, 0)
        sebelum = baca(self.tmp, "shot_plan.json")
        r = jalan(self.tmp)  # beat map menimpa VO nyata: wajib ditolak
        self.assertEqual(r.returncode, 2)
        self.assertIn("MENOLAK MENIMPA", r.stdout)
        self.assertIn("VO NYATA", r.stdout)
        self.assertEqual(baca(self.tmp, "shot_plan.json"), sebelum)

    def test_guard_identik_lolos_dan_paksa_eksplisit(self):
        self.assertEqual(jalan(self.tmp).returncode, 0)
        self.assertEqual(jalan(self.tmp).returncode, 0)  # identik
        r = jalan(self.tmp, "--vo-manifest", self.manifest)
        self.assertEqual(r.returncode, 2)  # beda tanpa flag
        r = jalan(self.tmp, "--vo-manifest", self.manifest,
                  "--paksa-timpa")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(baca(self.tmp, "shot_plan.json")
                         ["total_durasi_dtk"], 29.0)


if __name__ == "__main__":
    unittest.main()
