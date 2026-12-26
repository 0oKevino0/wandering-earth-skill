#!/usr/bin/env python3
"""画带尺寸的图纸，得到一段可以直接嵌进页面的 SVG：贴在边框上的毫米标尺、点阵、中心线、外形、孔、尺寸线、局部放大。
位置一律用毫米，原点是零件左下包络角。灰白画基准件，肉橙留给第二个零件和对不上的地方。

    from drawing import Drawing, AMBER
    d = Drawing(160, 84, label="给读屏软件的一句话：这张图说明什么")
    d.chamfer_rect(0, 0, 160, 84, 14)              # 外形，四角切 14
    d.centrelines(xs=[16, 144], ys=[14, 70])
    for x in (16, 144):
        for y in (14, 70): d.hole(x, y, 3.5)
    d.hdim(16, 144, y=55, text="128", tag="A"); d.vdim(14, 70, text="56")
    svg = d.svg()

命令行：python drawing.py demo -o overlay.svg     两块板的孔距对不上，叠在一起看
字体用套件里的 WE Raj N、WE DIN N、WE Hei，页面要加载 kit/fonts.css；单独存成 svg 时会退回系统字体。
"""

import itertools
import sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错

# 字母和编号用 Rajdhani，尺寸数字用 D-DIN，中文用思源黑体 Medium；类名留给页面改样式
EN = 'class="t-code" font-family="WE Raj N, Rajdhani, Noto Sans SC, sans-serif"'
NUM = 'class="t-dim" font-family="WE DIN N, D-DIN, DIN Alternate, Bahnschrift, Rajdhani, sans-serif"'
CN = 'class="t-cn" font-family="WE Hei, Noto Sans SC, PingFang SC, Microsoft YaHei, sans-serif" font-weight="500"'
INK, DIM, LINE, AMBER, FEED, PANEL = "#f1f3f2", "#a6ada9", "#747977", "#f6ab8c", "#0b0c0c", "#151818"
_ids = itertools.count(1)


class Drawing:
    LEFT, TOP, RIGHT, BOTTOM = 86, 74, 64, 52

    def __init__(self, width_mm, height_mm, label, plot_px=640):
        self.w, self.h, self.label = width_mm, height_mm, label
        self.s = plot_px / float(width_mm)  # px per mm
        self.W = self.LEFT + plot_px + self.RIGHT
        self.H = int(round(self.TOP + height_mm * self.s + self.BOTTOM))
        self.uid = "wed%d" % next(_ids)
        self.parts = []

    # coordinate helpers -------------------------------------------------
    def X(self, mm):
        return round(self.LEFT + mm * self.s, 2)

    def Y(self, mm):
        return round(self.TOP + (self.h - mm) * self.s, 2)

    def _add(self, s):
        self.parts.append(s)
        return self

    # geometry -----------------------------------------------------------
    def chamfer_rect(self, x, y, w, h, c=0, fill=PANEL, stroke=INK, dash=None, width=1.5):
        """Rectangle with equal 45 degree corner cuts of size c (0 gives a plain rectangle)."""
        pts = [
            (x + c, y + h),
            (x + w - c, y + h),
            (x + w, y + h - c),
            (x + w, y + c),
            (x + w - c, y),
            (x + c, y),
            (x, y + c),
            (x, y + h - c),
        ]
        return self.polygon(pts, fill, stroke, dash, width)

    def polygon(self, pts_mm, fill=PANEL, stroke=INK, dash=None, width=1.5):
        d = "M" + "L".join("%g %g" % (self.X(px), self.Y(py)) for px, py in pts_mm) + "Z"
        extra = ' stroke-dasharray="%s"' % dash if dash else ""
        return self._add(
            '<path d="%s" fill="%s" stroke="%s" stroke-width="%g"%s></path>' % (d, fill, stroke, width, extra)
        )

    def centrelines(self, xs=(), ys=()):
        d = "".join("M%g 28V%g" % (self.X(x), self.Y(0) + 20) for x in xs)  # run up into the ruler
        d += "".join("M34 %gH%g" % (self.Y(y), self.X(self.w) + 38) for y in ys)
        return self._add(
            '<path d="%s" fill="none" stroke="#575C5A" stroke-width=".8" stroke-dasharray="14 4 2 4"></path>' % d
        )

    def hole(self, x, y, dia, stroke=INK):
        return self._add(
            '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="1.5"></circle>'
            % (self.X(x), self.Y(y), dia * self.s / 2, FEED, stroke)
        )

    def cross(self, x, y, arm_mm=2.75, color=AMBER, width=2):
        """Centre mark of a compared part. Amber by default: it is the thing being checked."""
        return self._add(self._cross(self.X(x), self.Y(y), arm_mm * self.s, color, width))

    @staticmethod
    def _cross(px, py, a, color, width):
        return '<path d="M%g %gh%gM%g %gv%g" fill="none" stroke="%s" stroke-width="%g"></path>' % (
            px - a,
            py,
            2 * a,
            px,
            py - a,
            2 * a,
            color,
            width,
        )

    # dimensions ---------------------------------------------------------
    def hdim(self, x1, x2, y, text, color=INK, tag=None, bg=PANEL):
        """Horizontal dimension between x1 and x2 (mm) at height y (mm). tag is a one-letter part label."""
        a, b, py = self.X(x1), self.X(x2), self.Y(y)
        s = '<path d="M%g %gH%gM%g %gl8-8M%g %gl8-8" fill="none" stroke="%s" stroke-width="1"></path>' % (
            a,
            py,
            b,
            a - 4,
            py + 4,
            b - 4,
            py + 4,
            color,
        )
        w, cx = 18 + 9 * len(text), (a + b) / 2
        s += (
            '<rect x="%g" y="%g" width="%g" height="22" fill="%s"></rect><text x="%g" y="%g" %s font-size="18" font-weight="700" fill="%s" text-anchor="middle">%s</text>'
            % (cx - w / 2, py - 11, w, bg, cx, py + 6, NUM, color, text)
        )
        if tag:
            s += (
                '<rect x="%g" y="%g" width="18" height="18" fill="%s"></rect><text x="%g" y="%g" %s font-size="13" font-weight="700" fill="%s" text-anchor="middle">%s</text>'
                % (cx - w / 2 - 24, py - 9, color, cx - w / 2 - 15, py + 5, EN, FEED, tag)
            )
        return self._add(s)

    def vdim(self, y1, y2, text, x=None, color=INK):
        """Vertical dimension. With x omitted it sits outside the part on the right."""
        px = self.X(self.w) + 30 if x is None else self.X(x)
        a, b = self.Y(y2), self.Y(y1)
        cy = (a + b) / 2
        bg = FEED if x is None else PANEL
        return self._add(
            '<path d="M%g %gV%gM%g %gl8-8M%g %gl8-8" fill="none" stroke="%s" stroke-width="1"></path><rect x="%g" y="%g" width="22" height="30" fill="%s"></rect><text x="%g" y="%g" %s font-size="18" font-weight="700" fill="%s" text-anchor="middle" transform="rotate(-90 %g %g)">%s</text>'
            % (
                px,
                a,
                b,
                px - 4,
                a + 4,
                px - 4,
                b + 4,
                color,
                px - 11,
                cy - 15,
                bg,
                px + 6,
                cy,
                NUM,
                color,
                px + 6,
                cy,
                text,
            )
        )

    def note(self, x, y, text, color=DIM, size=12, anchor="start", latin=False):
        return self._add(
            '<text x="%g" y="%g" %s font-size="%g" fill="%s" text-anchor="%s"%s>%s</text>'
            % (
                self.X(x),
                self.Y(y),
                EN if latin else CN,
                size,
                color,
                anchor,
                ' font-weight="600"' if latin else "",
                text,
            )
        )

    def detail(self, at, place, zoom=5, radius_mm=3.2, holes=(), crosses=(), gap=None, letter="A", caption=None):
        """Enlarged view of the area around `at` (mm), drawn at `place` (mm) and magnified `zoom` times.
        holes: (x, y, dia) drawn in ink. crosses: (x, y) drawn in amber.
        gap: ((x1, y1), (x2, y2), text) puts an amber dimension between two points inside the detail."""
        ax, ay = at
        cx, cy = self.X(place[0]), self.Y(place[1])
        k, R = self.s * zoom, radius_mm * self.s * zoom
        to = lambda mx, my: (cx + (mx - ax) * k, cy - (my - ay) * k)
        s = (
            '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="1" stroke-dasharray="4 3"></circle>'
            % (self.X(ax), self.Y(ay), radius_mm * self.s * 1.55, AMBER)
        )
        s += '<text x="%g" y="%g" %s font-size="13" font-weight="700" fill="%s">%s</text>' % (
            self.X(ax) - radius_mm * self.s * 1.55 - 2,
            self.Y(ay) - radius_mm * self.s * 1.55 - 2,
            EN,
            AMBER,
            letter,
        )
        s += '<path d="M%g %gL%g %g" fill="none" stroke="%s" stroke-width="1"></path>' % (
            self.X(ax) + radius_mm * self.s * 1.5,
            self.Y(ay) - 6,
            cx - R,
            cy + 4,
            AMBER,
        )
        s += '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="1"></circle>' % (
            cx,
            cy,
            R,
            FEED,
            AMBER,
        )
        for hx, hy, dia in holes:
            px, py = to(hx, hy)
            s += '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="1.5"></circle>' % (
                px,
                py,
                dia * k / 2,
                INK,
            ) + self._cross(px, py, 6, INK, 1.2)
        for qx, qy in crosses:
            px, py = to(qx, qy)
            s += self._cross(px, py, 1.0 * k, AMBER, 2.5)
        if gap:
            (x1, y1), (x2, y2), text = gap
            p1, p2 = to(x1, y1), to(x2, y2)
            top = min(p1[1], p2[1]) - 1.9 * k
            s += '<path d="M%g %gV%gM%g %gV%gM%g %gH%g" fill="none" stroke="%s" stroke-width="1"></path>' % (
                p1[0],
                p1[1] - 1.3 * k,
                top - 4,
                p2[0],
                p2[1] - 1.8 * k,
                top - 4,
                p1[0],
                top,
                p2[0],
                AMBER,
            )
            s += '<text x="%g" y="%g" %s font-size="15" font-weight="700" fill="%s" text-anchor="middle">%s</text>' % (
                (p1[0] + p2[0]) / 2,
                top - 7,
                NUM,
                AMBER,
                text,
            )
        if caption:
            s += '<text x="%g" y="%g" %s font-size="12" fill="%s" text-anchor="middle">%s</text>' % (
                cx,
                cy + R + 20,
                CN,
                DIM,
                caption,
            )
        return self._add(s)

    # frame --------------------------------------------------------------
    def mark_x(self, mm, color=INK):
        """Pointer on the top ruler at x = mm. Use it where a dimension ends, in that part's colour."""
        x = self.X(mm)
        return self._add('<path d="M%g 28l-5 -8h10z" fill="%s"></path>' % (x, color))

    def mark_y(self, mm, color=INK):
        y = self.Y(mm)
        return self._add('<path d="M34 %gl-8 -5v10z" fill="%s"></path>' % (y, color))

    def _frame(self):
        g = 5 * self.s
        W, H = self.W, self.H
        s = (
            '<svg viewBox="0 0 %d %d" role="img" aria-label="%s" style="display: block; width: 100%%; height: auto">'
            % (W, H, self.label)
        )
        s += (
            '<defs><pattern id="%s" width="%g" height="%g" patternUnits="userSpaceOnUse" x="%g" y="%g"><circle cx="0" cy="0" r=".9" fill="#2F3231"></circle></pattern></defs>'
            % (self.uid, g, g, self.LEFT, self.Y(0) % g)
        )
        s += (
            '<rect width="%d" height="%d" fill="%s"></rect><rect x="34" y="28" width="%d" height="%d" fill="url(#%s)"></rect>'
            % (W, H, FEED, W - 34, H - 28, self.uid)
        )
        # rulers sit on the viewport edges: ticks grow out of the border, so the scale is part of the frame
        s += (
            '<path d="M0 0H%dV28H34V%dH0Z" fill="#1B1C1C"></path><path d="M34 28H%dM34 28V%d" fill="none" stroke="%s" stroke-width="1"></path>'
            % (W, H, W, H, "#3B3E3D")
        )
        t, step = "", 20 if self.w > 60 else 10
        for mm in range(0, int(self.w) + 1, 5):
            t += "M%g 0V%d" % (self.X(mm), 10 if mm % 10 == 0 else 6)
        for mm in range(0, int(self.h) + 1, 5):
            t += "M0 %gH%d" % (self.Y(mm), 10 if mm % 10 == 0 else 6)
        s += '<path d="%s" fill="none" stroke="%s" stroke-width="1"></path>' % (t, LINE)
        s += '<g %s font-size="11" font-weight="500" fill="%s">' % (NUM, DIM)
        s += "".join(
            '<text x="%g" y="22" text-anchor="middle">%d</text>' % (self.X(mm), mm)
            for mm in range(0, int(self.w) + 1, step)
        )
        s += "".join(
            '<text x="30" y="%g" text-anchor="end">%d</text>' % (self.Y(mm) + 4, mm)
            for mm in range(0, int(self.h) + 1, step)
        )
        s += (
            '<text x="17" y="18" text-anchor="middle" fill="%s">mm</text><text x="%d" y="22" text-anchor="end" fill="%s">X</text><text x="30" y="%d" text-anchor="end" fill="%s">Y</text></g>'
            % (LINE, W - 8, INK, H - 10, INK)
        )
        bar = 20 if self.w >= 60 else 5
        x2 = self.X(self.w)
        x1 = x2 - bar * self.s
        s += (
            '<path d="M%g %dH%gM%g %dV%dM%g %dV%d" fill="none" stroke="%s" stroke-width="1"></path><text x="%g" y="%d" %s font-size="11" font-weight="600" fill="%s" text-anchor="end">%d mm</text>'
            % (x1, H - 18, x2, x1, H - 23, H - 13, x2, H - 23, H - 13, DIM, x1 - 8, H - 14, NUM, DIM, bar)
        )
        return s

    def svg(self):
        return self._frame() + "".join(self.parts) + "</svg>"


def demo():
    """Two plates share a 160 x 84 outline. A has holes at x 16/144, the tool default B at x 14/146."""
    d = Drawing(
        160, 84, label="叠图：圆是 A 的孔，十字是 B 的孔心，横向每侧差 2 毫米。A 孔距 128，B 孔距 132，纵向都是 56"
    )
    d.chamfer_rect(0, 0, 160, 84, 14)
    d.centrelines(xs=[16, 144], ys=[14, 70])
    for x in (16, 144):
        for y in (14, 70):
            d.hole(x, y, 3.5)
    for x in (14, 146):
        for y in (14, 70):
            d.cross(x, y)
    d.hdim(16, 144, y=56.5, text="128", tag="A")
    d.hdim(14, 146, y=47, text="132", color=AMBER, tag="B")
    d.vdim(14, 70, text="56")
    for x in (16, 144):
        d.mark_x(x)
    for x in (14, 146):
        d.mark_x(x, AMBER)
    for y in (14, 70):
        d.mark_y(y)
    d.detail(
        at=(15, 14),
        place=(64, 22.5),
        holes=[(16, 14, 3.5)],
        crosses=[(14, 14)],
        gap=((14, 14), (16, 14), "2"),
        caption="局部 A，放大 5 倍",
    )
    return d.svg()


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["demo"]:
        svg = demo().replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        if "-o" in args:
            with open(args[args.index("-o") + 1], "w", encoding="utf-8") as f:
                f.write(svg)
        else:
            sys.stdout.write(svg)
    else:
        print(__doc__)
        sys.exit(0 if {"-h", "--help"} & set(args) else 2)
