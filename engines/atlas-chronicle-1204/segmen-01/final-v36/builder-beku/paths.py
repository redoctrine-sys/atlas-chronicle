"""Satu-satunya tempat path aset. Semua bisa diganti lewat environment variable."""
import os

WORK = os.environ.get('MC_WORK', os.getcwd())
FONTS = os.path.join(WORK, 'fonts') + os.sep
BASE = os.environ.get('MC_BASE', os.path.join(WORK, 'img', 'base4k.png'))
# B3 (Opus review Song v2, 2026-12-09): peta dasar TANPA label + lapisan label terpisah.
# Mesin memakai BASE_NL sebagai dasar dan mengomposit LABELS_PNG DI ATAS pin
# (urutan: tanpa-label -> wash/border -> pin/anchor/leader -> label -> tag/panel/rel).
BASE_NL = os.environ.get('MC_BASE_NL', os.path.join(WORK, 'img', 'base4k-tanpa-label.png'))
LABELS_PNG = os.environ.get('MC_LABELS_PNG', os.path.join(WORK, 'img', 'peta-dunia-1204-label-v4.png'))
PAINT = os.environ.get('MC_PAINT', os.path.join(WORK, 'img', 'delacroix.jpg'))
LABELS = os.environ.get('MC_LABELS', os.path.join(WORK, 'img', 'label_boxes.json'))
FAMILIES = os.environ.get('MC_FAMILIES', os.path.join(WORK, 'keluarga', 'peta-keluarga.json'))
OUT = os.environ.get('MC_OUT', os.path.join(WORK, 'out'))


def out(*parts):
    return os.path.join(OUT, *parts)
