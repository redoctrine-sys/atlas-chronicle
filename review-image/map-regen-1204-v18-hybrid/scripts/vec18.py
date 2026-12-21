"""v18-hybrid: record PIL-style draw calls as SVG primitives (same geometry as the raster symbols, working px)."""
import math
class Rec:
    def __init__(self, out): self.out = out
    @staticmethod
    def _c(col, key='fill'):
        if col is None: return f'{key}="none"'
        if isinstance(col, (int, float)): return f'{key}="none"'
        r, g, b = col[:3]; a = col[3] / 255 if len(col) > 3 else 1
        return f'{key}="rgb({r},{g},{b})"' + (f' {key}-opacity="{a:.3f}"' if a < 0.999 else '')
    @staticmethod
    def _pts(xy):
        xy = list(xy)
        if xy and not hasattr(xy[0], '__len__'): xy = list(zip(xy[0::2], xy[1::2]))
        return xy
    def ellipse(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        self.out.append(f'<ellipse cx="{(x0+x1)/2:.1f}" cy="{(y0+y1)/2:.1f}" rx="{abs(x1-x0)/2:.1f}" ry="{abs(y1-y0)/2:.1f}" {self._c(fill)} {self._c(outline,"stroke")} stroke-width="{width}"/>')
    def arc(self, box, start, end, fill=None, width=1):
        x0, y0, x1, y1 = box; cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, abs(x1-x0)/2, abs(y1-y0)/2
        a0, a1 = math.radians(start), math.radians(end); big = 1 if ((end - start) % 360) > 180 else 0
        self.out.append(f'<path d="M{cx+rx*math.cos(a0):.1f},{cy+ry*math.sin(a0):.1f} A{rx:.1f},{ry:.1f} 0 {big} 1 {cx+rx*math.cos(a1):.1f},{cy+ry*math.sin(a1):.1f}" fill="none" {self._c(fill,"stroke")} stroke-width="{width}"/>')
    def line(self, xy, fill=None, width=1, joint=None):
        p = self._pts(xy); self.out.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p)}" fill="none" {self._c(fill,"stroke")} stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
    def polygon(self, xy, fill=None, outline=None, width=1):
        p = self._pts(xy); self.out.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p)}" {self._c(fill)} {self._c(outline,"stroke")} stroke-width="{width if outline else 0}" stroke-linejoin="round"/>')
class Tee:
    """Draw on the raster (kept only to build the hillshade-off mask / overlap gate) AND record SVG."""
    def __init__(self, raster, rec): self.r, self.v = raster, rec
    def ellipse(self, *a, **k): self.r.ellipse(*a, **k); self.v.ellipse(*a, **k)
    def arc(self, *a, **k): self.r.arc(*a, **k); self.v.arc(*a, **k)
    def line(self, *a, **k): self.r.line(*a, **k); self.v.line(*a, **k)
    def polygon(self, *a, **k): self.r.polygon(*a, **k); self.v.polygon(*a, **k)
