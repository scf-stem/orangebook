"""Draw one OrangeBook teacher prompt on a ReportLab canvas, in points."""
import re
from reportlab.pdfbase import pdfmetrics as m
from reportlab.lib.colors import HexColor as C

def note(c, H, x, y, s, *, pen, print_font, right, key='', kind='bulb', z=13.4):
    """Use a top-down baseline and registered fonts. Reserve 28 pt left of x."""
    if kind not in ('bulb', 'arrow', 'circle') or not s.strip() or '\n' in s or (not 13 <= z <= 14):
        raise ValueError('Use a single short prompt at 13–14 pt and a supported mark')
    if kind == 'circle' and (not key) or (key and s.count(key) != 1):
        raise ValueError('Choose one unambiguous phrase')
    if x < 28 or y < 20 or y > H - 7:
        raise ValueError('Reserve space for the mark')

    def txt(a, b, t, size, col, font):
        c.setFillColor(C(col))
        c.setFont(font, size)
        c.drawString(a, H - b, t)

    def dot(a, b, r, col):
        c.setFillColor(C(col))
        c.circle(a, H - b, r, fill=1, stroke=0)
    technical = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789°%.℃Ωμ×÷−+=±²³/‰'
    ink = '#9C3C12'
    red = '#B33426'

    def render(st, show=False):
        off = 0
        for part in re.split('([' + re.escape(technical) + ']+)', st):
            if not part:
                continue
            f, sz = (print_font, z * 0.83) if part.strip() and part[0] in technical else (pen, z)
            if show:
                txt(x + off, y, part, sz, ink, f)
            off += m.stringWidth(part, f, sz)
        return off
    if kind == 'circle':
        s = s.replace(key, ' ' + key + ' ', 1)
    if x + render(s) + 6 > right:
        raise ValueError('Shorten the prompt or move to a wider column')
    c.saveState()
    try:

        def draw(x, y, pts, col=ink, lw=1.2):
            c.saveState()
            c.setLineWidth(lw)
            c.setLineCap(1)
            c.setLineJoin(1)
            c.setStrokeColor(C(col))
            path = c.beginPath()
            path.moveTo(x + pts[0], H - y - pts[1])
            i = 2
            while i < len(pts):
                if i + 6 <= len(pts):
                    path.curveTo(x + pts[i], H - y - pts[i + 1], x + pts[i + 2], H - y - pts[i + 3], x + pts[i + 4], H - y - pts[i + 5])
                    i += 6
                else:
                    path.lineTo(x + pts[i], H - y - pts[i + 1])
                    i += 2
            c.drawPath(path)
            c.restoreState()
        a = x - 24
        b = y - 12
        if kind == 'bulb':
            draw(a, b, [6, 11, 6, 9, 1, 7, 4, 2, 7, -3, 16, 0, 14, 6, 14, 8, 11, 9, 11, 11, 10, 11, 7, 12, 6, 11])
            for v in [[7, 14, 10, 13.6], [1, 1, -1, -1], [8, -3, 8, -5], [16, 1, 18, -1], [8, 10, 8, 6, 10, 5]]:
                draw(a, b, v, lw=1)
        elif kind == 'arrow':
            draw(a, b, [0, 0, 1, 9, 7, 12, 17, 7, 11, 6])
            draw(a, b, [17, 7, 13, 12])
        else:
            draw(a, b, [11, -1, 10, 2, 9, 5, 9, 8], red, 1.85)
            dot(a + 8, b + 12, 1.18, red)
        render(s, True)
        if key and key in s:
            a = x + render(s.split(key)[0])
            w = render(key)
            if kind == 'circle':
                draw(a, y, [w * 0.74, -12, -4, -17, -11, 3, w * 0.36, 3, w + 10, 6, w + 11, -12, w * 0.64, -11.5], red, 1.03)
            else:
                draw(a, y, [0, 2.5, w * 0.29, 4, w * 0.64, 1.1, w, 2.2], ink, 1.05)
    finally:
        c.restoreState()
