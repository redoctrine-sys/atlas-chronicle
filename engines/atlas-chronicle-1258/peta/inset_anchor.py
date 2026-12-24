#!/usr/bin/env python3
"""Inset anchor 272x154 (L7): world polos + satu pin + satu nama, tanpa
legend, untuk ditempel di still/data sheet. Panel = draw_inset_panel
(plakat + border yang sama dengan inset ep2); ep2_frame.py tidak dipakai
dan tidak diubah.

    im = inset_anchor(lat, lon, "Tunis")   # RGBA 272x154
    tempel_inset(still, im)                # kanan atas (1560, 80)

Butuh render_peta_dunia_1258.py --polos (dasar tanpa border/judul).
"""
import sys

from PIL import Image, ImageDraw

import api_world
from api_world import world

if world.ENGINE_BLOCK not in sys.path:
    sys.path.insert(0, world.ENGINE_BLOCK)
from mapstyle.frame_furniture import draw_inset_panel, furniture_font  # noqa: E402

W, H = 272, 154
XY_FRAME = (1560, 80)           # posisi inset ep2 di frame 1920x1080
PAD = 7                         # tepi peta di dalam panel
R_INSET = 6
INK, HALO = (62, 44, 28), (244, 236, 216)


def inset_anchor(lat, lon, nama, base=None):
    """Gambar RGBA 272x154. base = world polos 1920x1080 tanpa border."""
    if base is None:
        base = Image.open(world.OUT_POLOS_DASAR)
    assert base.size == (1920, 1080), base.size
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_inset_panel(im, (0, 0, W, H), base)
    mw, mh = W - 2 * PAD, H - 2 * PAD
    px, py = api_world.posisi_ll(lat, lon)
    x, y = PAD + px / 1920 * mw, PAD + py / 1080 * mh
    api_world.tempel_pin(im, (x, y), api_world.pin("nyala", R_INSET))
    d = ImageDraw.Draw(im)
    ukuran = 16
    font = furniture_font(ukuran, weight="Bold")
    jarak = R_INSET + 4
    lebar = d.textlength(nama, font=font)
    while lebar > mw / 2 - jarak and ukuran > 11:
        ukuran -= 1
        font = furniture_font(ukuran, weight="Bold")
        lebar = d.textlength(nama, font=font)
    kanan = x + jarak + lebar <= W - PAD - 3
    tx = x + jarak if kanan else x - jarak
    ty = min(max(y, PAD + ukuran), H - PAD - ukuran)
    d.text((tx, ty), nama, font=font, fill=INK, anchor="lm" if kanan else "rm",
           stroke_width=3, stroke_fill=HALO)
    return im


def tempel_inset(frame, inset, xy=XY_FRAME):
    frame.paste(inset, xy, inset)
    return frame
