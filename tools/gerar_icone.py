"""Gera o icone original do app (controle metade em pixels, metade liso) para Android e Windows."""
import math, os
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RES = R + '/app/src/main/res/'
C = 3
def inside(x, y):
    if math.hypot(x-31, y-62) < 14 or math.hypot(x-77, y-62) < 14: return True
    dx, dy = max(36-x, 0, x-72), max(52-y, 0, y-52)
    return math.hypot(dx, dy) < 14
runs = []
for j in range(11, 27):
    y = j*C; xs = [i*C for i in range(0, 18) if inside(i*C+1.5, y+1.5)]
    if xs: runs.append((min(xs), y))
PIX = ''.join(f'M{x},{y}H54V{y+C}H{x}Z' for x, y in runs)
SMOOTH = ['M54,38H72a14,14 0 0 1 0,28H54Z', 'M77,48a14,14 0 0 1 0,28a14,14 0 0 1 0,-28Z']
DPAD = [(33, 45, 39, 63), (27, 51, 45, 57)]
BTN = [(72, 45.5, '#E4572E'), (79.5, 53, '#F2B134'), (64.5, 53, '#2F7DD1'), (72, 60.5, '#12B5A6')]
INK, WHITE = '#16304F', '#FFFFFF'

def vector(name, scale, bg):
    p = lambda c, d: f'      <path android:fillColor="{c}" android:pathData="{d}"/>\n'
    o = '<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
    grad = '<aapt:attr name="android:fillColor"><gradient android:startX="0" android:startY="0" android:endX="70" android:endY="108"><item android:offset="0" android:color="#1F86E8"/><item android:offset="1" android:color="#35CDBB"/></gradient></aapt:attr>'
    if bg == 'full': o += f'    <path android:pathData="M0,0h108v108h-108Z">{grad}</path>\n'
    if bg == 'round': o += f'    <path android:pathData="M28,2H80A26,26 0 0 1 106,28V80A26,26 0 0 1 80,106H28A26,26 0 0 1 2,80V28A26,26 0 0 1 28,2Z">{grad}</path>\n'
    if scale:
        o += f'    <group android:pivotX="54" android:pivotY="55" android:scaleX="{scale}" android:scaleY="{scale}" android:translateY="-1">\n'
        o += '      <group android:translateY="3">\n' + ''.join(p('#3016304F', d) for d in [PIX]+SMOOTH) + '      </group>\n'
        o += ''.join(p(WHITE, d) for d in [PIX]+SMOOTH)
        o += ''.join(p(INK, f'M{a},{b}H{c}V{d}H{a}Z') for a, b, c, d in DPAD)
        o += ''.join(p(c, f'M{x-4},{y}a4,4 0 1 0 8,0a4,4 0 1 0 -8,0Z') for x, y, c in BTN) + '    </group>\n'
    open(RES + 'drawable/' + name, 'w').write(o + '</vector>\n')
vector('logo.xml', 1.18, 'round'); vector('ic_fg.xml', .92, ''); vector('ic_bg.xml', 0, 'full')

S = 1024; k = S/108
bg = Image.new('RGBA', (S, S)); px = bg.load()
A, B = (0x1F, 0x86, 0xE8), (0x35, 0xCD, 0xBB)
row = Image.new('RGB', (256, 256))
row.putdata([tuple(round(a+(b-a)*min(1, max(0, (x*70+y*108)/256*108/(70**2+108**2)))) for a, b in zip(A, B)) for y in range(256) for x in range(256)])
mask = Image.new('L', (S, S)); ImageDraw.Draw(mask).rounded_rectangle([2*k, 2*k, 106*k, 106*k], 26*k, fill=255)
bg.paste(row.resize((S, S), Image.BICUBIC), (0, 0), mask)
def pad(c, dy, inner):
    l = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(l); z = 1.18
    X = lambda x: ((x-54)*z+54)*k
    Y = lambda y: ((y+dy-55)*z+54)*k
    for x, y in runs: d.rectangle([X(x), Y(y), X(54), Y(y+C)], fill=c)
    d.rounded_rectangle([X(44), Y(38), X(86), Y(66)], 14*z*k, fill=c); d.ellipse([X(63), Y(48), X(91), Y(76)], fill=c)
    if inner:
        for a, b, e, f in DPAD: d.rectangle([X(a), Y(b), X(e), Y(f)], fill=INK)
        for x, y, q in BTN: d.ellipse([X(x-4), Y(y-4), X(x+4), Y(y+4)], fill=q)
    return l
bg.alpha_composite(pad((0x16, 0x30, 0x4F, 0x30), 3, False)); bg.alpha_composite(pad((255, 255, 255, 255), 0, True))
bg.resize((256, 256), Image.LANCZOS).save(R + '/desktop/assets/smwhd.ico', sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
i = bg.resize((256, 256), Image.LANCZOS); i.save(R + '/desktop/assets/logo.png'); open(R + '/desktop/assets/logo.rgba', 'wb').write(i.tobytes())
