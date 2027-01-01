#!/usr/bin/env python3
"""Draw the timeline's ink-and-wash SVGs in the manner of the 1837 Kalama map:
hoʻokupu offerings (kalo, puaʻa, kapa, ʻōʻō), poll tax coins, and a trading brig.
Run: python3 art/build_art.py"""
import math, random
from pathlib import Path
OUT = Path(__file__).parent
INK, OLIVE, OCHRE, RED, SLATE, EARTH = '#2b2a26', '#8b8a45', '#cf9f3a', '#a8392f', '#5f5040', '#a98a5f'
W, H = 220, 190
random.seed(7)

def svg(name, body, defs='', W=W, H=H):
    (OUT / f'{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>'
        '<filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="4"/>'
        '<feDisplacementMap in="SourceGraphic" scale="2.2" xChannelSelector="R" yChannelSelector="G"/></filter>'
        f'{defs}</defs><g filter="url(#w)" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n')

def line(d, w=1.1, extra=''): return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}" {extra}/>'
def wash(d, c, o=.55): return f'<path d="{d}" fill="{c}" fill-opacity="{o}" transform="translate(1.6 1.2)"/>'
def clip(i, d): return f'<clipPath id="{i}"><path d="{d}"/></clipPath>'
def hatch(cid, x0, y0, x1, y1, gap=3, ang=55, w=.6):
    """parallel strokes over a box, clipped to shape cid"""
    t, out, L = math.radians(ang), [], math.hypot(x1-x0, y1-y0)
    cx, cy, n = (x0+x1)/2, (y0+y1)/2, int(L/gap/2)+1
    hw, hh = (x1-x0)/2, (y1-y0)/2
    for k in range(-n, n+1):
        px, py = cx - math.sin(t)*k*gap, cy + math.cos(t)*k*gap
        ts = []
        for s in range(-int(L), int(L)+1):
            if abs(px+math.cos(t)*s-cx) <= hw and abs(py+math.sin(t)*s-cy) <= hh: ts.append(s)
        if ts:
            a, b = ts[0]+random.uniform(0, 4), ts[-1]-random.uniform(0, 7)
            if b > a: out.append(f'M{px+math.cos(t)*a:.1f} {py+math.sin(t)*a:.1f}L{px+math.cos(t)*b:.1f} {py+math.sin(t)*b:.1f}')
    return f'<g clip-path="url(#{cid})">{line("".join(out), w)}</g>'

# --- kalo: a whole pulled plant -------------------------------------------
LEAF = 'M0 0C-3 -13 -17 -20 -25 -12C-34 0 -22 30 0 54C22 30 34 0 25 -12C17 -20 3 -13 0 0Z'
HALF = 'M0 0C3 -13 17 -20 25 -12C34 0 22 30 0 54Z'
VEIN = 'M0 0L0 50M0 2L-19 -11M0 2L19 -11M0 9Q-12 9 -25 4M0 9Q12 9 25 4M0 19Q-10 21 -20 19M0 19Q10 21 20 19M0 30Q-6 33 -12 32M0 30Q6 33 12 32'
def leaf(x, y, r, s): return (f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><path d="{LEAF}" fill="#fff"/>{wash(LEAF, OLIVE, .62)}'
    f'{hatch("half", 0, -20, 32, 54, 2.7, 62, .55)}{line(VEIN, .7)}{line(LEAF, 1.3)}</g>')
CORM = 'M100 128C95 136 90 148 92 160C94 172 102 180 109 181C117 180 124 172 126 160C128 148 123 136 118 128Q109 124 100 128Z'
stems = 'M103 131C98 110 84 84 58 60M107 130C106 104 104 70 106 36M111 130C114 112 128 84 156 58M115 131C124 122 142 116 166 116'
roots = 'M93 158Q82 162 74 172M95 166Q86 174 82 182M102 177Q100 183 95 187M114 178Q116 184 122 188M121 170Q130 176 134 184M125 160Q136 164 143 173M91 150Q82 151 77 156'
svg('kalo', line(roots, .8) + f'<path d="{stems}" fill="none" stroke="{INK}" stroke-width="5.4"/><path d="{stems}" fill="none" stroke="#e9dfc9" stroke-width="3.2"/>'
    f'<path d="{CORM}" fill="#fff"/>' + wash(CORM, EARTH, .7) + hatch('corm', 110, 126, 130, 182, 2.6, 60)
    + line('M96 136Q109 141 122 136M92 145Q109 151 126 145M91 154Q109 161 127 154M93 163Q109 170 125 163M98 172Q109 177 120 172', .8) + line(CORM, 1.4)
    + leaf(166, 116, -38, .62) + leaf(58, 60, 30, .95) + leaf(156, 58, -28, .98) + leaf(106, 36, 2, 1.05),
    clip('half', HALF) + clip('corm', CORM))

# --- puaʻa: the lean, long-snouted island pig -----------------------------
PIG = ('M19 104C18 99 20 96 25 94C36 89 46 82 55 72C61 65 70 61 82 58C100 52 126 51 148 56C168 60 182 70 187 86'
       'C190 97 188 107 183 115C181 122 186 129 184 137L183 158L173 158L171 141C166 133 158 128 152 123'
       'C134 131 112 132 94 127L92 142L91 158L81 158L79 140C75 131 70 125 66 118C54 120 42 117 32 113C25 112 20 110 19 104Z')
FAR = 'M104 128L106 144L105 156L113 156L115 129ZM150 124C154 134 154 142 153 156L161 156L164 134Z'
EAR = 'M60 71C59 60 65 50 76 46C79 56 76 68 68 76Z'
bristle = ''.join(f'M{x} {y:.1f}l{5+random.uniform(-1,2):.1f} {-6+random.uniform(-2,1):.1f}' for x, y in
    [(x, 58.5-6*math.sin(math.pi*min(1, (x-78)/80)) + max(0, x-140)*.12) for x in range(80, 158, 3)])
coat = ''.join(f'M{x:.0f} {y:.0f}q5 1 9 4' for x, y in [(random.uniform(88, 170), random.uniform(64, 100)) for _ in range(46)])
svg('puaa', line('M14 159Q60 155 112 159T208 158M30 165Q64 162 96 165M128 165Q160 162 190 165', .7)
    + f'<path d="{FAR}" fill="{SLATE}" fill-opacity=".85"/>' + line(FAR, 1)
    + f'<path d="{PIG}" fill="#fff"/>' + wash(PIG, SLATE, .62)
    + hatch('pig', 60, 104, 188, 160, 2.8, 58, .7) + hatch('pig', 92, 116, 170, 134, 2.8, 118, .6) + hatch('pig', 168, 70, 190, 120, 3, 70, .6) + hatch('pig', 26, 102, 66, 122, 2.8, 50, .6)
    + line(coat, .6) + line(bristle, 1) + line(PIG, 1.5)
    + f'<path d="{EAR}" fill="#b5a895"/>' + hatch('ear', 62, 46, 80, 78, 2.4, 70) + line(EAR, 1.3)
    + line('M187 86C193 91 195 100 193 112M193 112l-3 8M193 112l0 9M193 112l3 7M25 94C28 99 28 106 25 111M28 106Q38 104 47 106', 1.2)
    + f'<ellipse cx="22" cy="102" rx="1" ry="1.8" fill="{INK}"/><path d="M47 86q4 -3 7 0q-3 3 -7 0Z" fill="{INK}"/>' + line('M46 83l9 1M81 151l10 0M173 151l10 0', .9),
    clip('pig', PIG) + clip('ear', EAR))

# --- kapa: folded, printed bark cloth -------------------------------------
TOP = 'M34 76L150 52L194 102L74 132Z'
P = lambda u, v: (34+u*(150-34)+v*(74-34)+u*v*(194-150-74+34), 76+u*(52-76)+v*(132-76)+u*v*(102-52-132+76))
def seg(a, b): (x, y), (X, Y) = P(*a), P(*b); return f'M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}'
def poly(*p): return 'M' + 'L'.join('%.1f %.1f' % P(*q) for q in p) + 'Z'
pat = ''
for b in range(4):                                   # four printed bands across the cloth
    u = .04 + b*.245
    n = 9
    for k in range(n):                               # facing rows of triangles
        v, d = k/n+.01, 1/n-.02
        pat += f'<path d="{poly((u, v), (u, v+d), (u+.062, v+d/2))}" fill="{RED if b % 2 else INK}" fill-opacity=".85"/>'
        pat += f'<path d="{poly((u+.135, v), (u+.135, v+d), (u+.073, v+d/2))}" fill="{RED if b % 2 else INK}" fill-opacity=".85"/>'
    pat += line(''.join(seg((u+.155+i*.017, 0), (u+.155+i*.017, 1)) for i in range(4)), .8)
def drop(k): return f'M34 {76+k}L74 {132+k}L194 {102+k}'
SIDE = 'M34 76L74 132L194 102L194 119L74 150C58 134 36 106 34 93Z'
svg('kapa', f'<path d="{SIDE}" fill="#fff"/>' + wash(SIDE, OCHRE, .38) + hatch('side', 32, 76, 76, 168, 2.8, 20, .6) + ''
    + ''.join(line(drop(k), 1.1) for k in (4.3, 8.6, 12.9)) + line('M34 93C36 106 58 134 74 150L194 119', 1.5) + line('M34 76Q31 84 34 93M194 102q3 3 0 4.3q3 2 0 4.3q3 2 0 4.3q3 2 0 4.1M74 132q-4 2 0 4.3q-4 2 0 4.3q-4 2 0 4.3q-4 2 0 5', 1.2)
    + f'<path d="{TOP}" fill="#fff"/>' + wash(TOP, OCHRE, .3) + pat + line(TOP, 1.5)
    + line('M84 156L204 125M92 160L190 135', .6), clip('side', SIDE))

# --- ʻōʻō: digging stick in turned earth ----------------------------------
STICK = 'M150 12C153 10 158 12 158 16L113 124L101 148L95 145L102 120Z'
MOUND = 'M22 158C34 144 52 146 64 137C78 127 92 130 104 138C122 134 138 142 152 144C172 146 190 150 202 160C160 168 70 168 22 158Z'
clods = ''.join(f'M{x} {y}q{r} {-r*1.3:.1f} {2*r} 0q{-r} {r*.8:.1f} {-2*r} 0' for x, y, r in [(50, 153, 5), (70, 147, 6), (120, 152, 6), (142, 155, 4), (166, 156, 5), (88, 157, 4), (34, 158, 3), (184, 159, 3)])
def sprout(x, y, s): return (f'<g transform="translate({x} {y}) scale({s})">{line("M0 0Q-6 -22 -18 -36M0 0Q3 -26 2 -50M0 0Q8 -18 20 -28", 2.2)}'
    + leaf(-18, -36, 32, .42) + leaf(20, -28, -34, .42) + leaf(2, -50, 2, .5) + '</g>')
svg('oo', f'<path d="{MOUND}" fill="#fff"/>' + wash(MOUND, EARTH, .55)
    + f'<path d="{STICK}" fill="#fff"/>' + wash(STICK, OCHRE, .55) + line('M154 18L112 120M151 22L108 126M149 34L112 112M155 24L124 98', .6) + line(STICK, 1.4)
    + f'<path d="M84 142C92 136 112 138 118 144C112 152 92 153 84 142Z" fill="#cdb997"/>' + line('M84 142C92 136 112 138 118 144', 1.1)
    + hatch('mound', 22, 148, 202, 168, 3, 55, .6) + hatch('mound', 60, 130, 84, 160, 3, 115, .5) + line(clods, .9) + line(MOUND, 1.3) + sprout(56, 144, .95) + sprout(178, 150, .72),
    clip('half', HALF) + clip('mound', MOUND) + clip('stick', STICK))

# --- poll tax: coins to one scale, a dollar down to an eighth --------------
def coin(name, r, label, size):
    cx, cy = 80, 84
    c = lambda q: f'M{cx-q} {cy}a{q} {q} 0 1 0 {2*q} 0a{q} {q} 0 1 0 {-2*q} 0Z'
    n = int(r*1.5)
    reed = ''.join(f'M{cx+math.cos(a)*(r-.5):.1f} {cy+math.sin(a)*(r-.5):.1f}L{cx+math.cos(a)*(r-4):.1f} {cy+math.sin(a)*(r-4):.1f}'
                   for a in (2*math.pi*k/n for k in range(n)))
    dots = ''.join(f'<circle cx="{cx+math.cos(a)*(r-9):.1f}" cy="{cy+math.sin(a)*(r-9):.1f}" r=".9" fill="{INK}"/>'
                   for a in (2*math.pi*k/(n//2) for k in range(n//2)))
    svg(name, f'<path d="{c(r)}" fill="#fff" />' + wash(c(r), '#9a978c', .5) + hatch('face', cx, cy-r, cx+r, cy+r, 3, 62, .55)
        + f'<circle cx="{cx}" cy="{cy}" r="{r*.56:.1f}" fill="#efede6"/>' + line(c(r), 1.6) + line(reed, .8) + line(c(round(r*.56, 1)), .9) + dots
        + f'<text x="{cx}" y="{cy+size*.35:.1f}" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" font-weight="700" font-size="{size}" fill="{INK}">{label}</text>',
        clip('face', c(r)), 160, 168)
coin('coin-man', 74, '$1', 46); coin('coin-woman', 59, '½', 50); coin('coin-boy', 47, '¼', 40); coin('coin-girl', 38, '⅛', 33)

# --- import duty: a two-masted trading brig --------------------------------
HULL = 'M70 214C76 232 84 246 98 254L292 254C312 250 328 234 338 206L330 207C300 218 250 222 200 221C150 220 104 217 84 208L70 207Z'
def sail(cx, y, wt, wb, h):       # square sail, bellied to the right
    return (f'M{cx-wt} {y}Q{cx} {y+3} {cx+wt} {y}C{cx+wt+7} {y+h*.35:.0f} {cx+wb+9} {y+h*.7:.0f} {cx+wb} {y+h}'
            f'Q{cx+4} {y+h-9} {cx-wb} {y+h}C{cx-wb+8} {y+h*.7:.0f} {cx-wt+6} {y+h*.35:.0f} {cx-wt} {y}Z')
SAILS = [sail(150, 40, 20, 27, 34), sail(150, 80, 29, 38, 46), sail(150, 132, 40, 47, 56),
         sail(244, 30, 21, 29, 36), sail(244, 72, 31, 40, 48), sail(244, 126, 42, 49, 60)]
JIBS = ['M290 76L374 186L300 176C306 142 302 108 290 76Z', 'M300 110L348 190L296 184C300 158 302 132 300 110Z']
SPANK = 'M138 128L84 112C76 142 70 168 66 192L138 198Z'
waves = ''.join(f'M{x} {y}q{w/4:.0f} -5 {w/2:.0f} 0t{w/2:.0f} 0' for x, y, w in
    [(18, 252, 52), (300, 256, 60), (370, 250, 44), (40, 264, 70), (126, 262, 64), (204, 264, 76), (296, 268, 80), (70, 276, 84), (176, 277, 90), (284, 281, 70), (128, 289, 70), (232, 291, 60)])
svg('brig', line('M150 22L150 214M244 12L244 214', 3) + line('M330 206L398 178', 2.6)
    + line('M150 24L84 210M244 14L160 210M244 14L398 178M244 62L372 188M150 62L244 120M150 24L244 66M150 120L100 212M244 112L206 214M244 112L282 214', .6)
    + f'<path d="{SPANK}" fill="#fff"/>' + wash(SPANK, OCHRE, .3) + hatch('spank', 64, 110, 104, 200, 3.4, 80, .5) + line(SPANK, 1.2)
    + ''.join(f'<path d="{j}" fill="#fff"/>' + wash(j, OCHRE, .22) + line(j, 1.1) for j in JIBS)
    + ''.join(f'<path d="{s}" fill="#fff"/>' + wash(s, OCHRE, .24) + hatch(f's{i}', x-52, y, x-10, y+62, 3.2, 78, .5) + line(s, 1.2)
              for i, (s, x, y) in enumerate(zip(SAILS, (150, 150, 150, 244, 244, 244), (40, 80, 132, 30, 72, 126))))
    + f'<path d="{HULL}" fill="#fff"/>' + wash(HULL, SLATE, .75) + hatch('hull', 70, 226, 338, 256, 3, 12, .7)
    + line('M78 221C130 232 280 232 334 217', 1) + line(HULL, 1.6)
    + ''.join(f'<rect x="{x}" y="{y}" width="6" height="5" fill="#fff" stroke="{INK}" stroke-width=".8"/>' for x, y in [(112, 231), (142, 233), (172, 234), (202, 234), (232, 234), (262, 233), (292, 230)])
    + line(waves, .9), clip('hull', HULL) + clip('spank', SPANK) + ''.join(clip(f's{i}', s) for i, s in enumerate(SAILS)), 416, 300)
