# Draws the pixel decorations for the retro "game title screen" background and
# writes them into public/index.html between the DECO markers (CSS) and SCENE markers (HTML).
# Palette colours only (02_palette.png). Run: python3 make_deco.py
import base64, io, random, re
from PIL import Image

P = {'K': '#0C0E1A', 'N': '#172442', 'L': '#294575', 'O': '#F58A24', 'Y': '#F0BA3C',
     'B': '#E2C4A0', 'I': '#F5E8C9', 'W': '#805638', 'R': '#E82A2A'}

def png(rows):
    w = max(len(r) for r in rows); rows = [r.ljust(w, '.') for r in rows]
    im = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in P:
                h = P[c]; im.putpixel((x, y), (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255))
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), w, len(rows)

def moon():
    n = 14; rows = []
    for y in range(n):
        r = ''
        for x in range(n):
            d = ((x - 6.5) ** 2 + (y - 6.5) ** 2) ** .5
            r += 'K' if 5.6 < d <= 6.9 else ('Y' if d <= 5.6 else '.')
        rows.append(list(r))
    for x, y, c in [(4, 3, 'I'), (5, 3, 'I'), (3, 4, 'I'), (3, 5, 'I'), (8, 5, 'O'), (9, 5, 'O'), (8, 6, 'O'),
                    (5, 9, 'O'), (6, 9, 'O'), (9, 9, 'O'), (10, 8, 'O'), (4, 7, 'O')]:
        rows[y][x] = c
    return [''.join(r) for r in rows]

ART = {
 'moon': moon(),
 'heart': ['.KK...KK.', 'KRRK.KRRK', 'KRIRKRRRK', 'KRRRRRRRK', '.KRRRRRK.', '..KRRRK..', '...KRK...', '....K....'],
 'spark': ['...Y...', '...Y...', '..YIY..', 'YYIIIYY', '..YIY..', '...Y...', '...Y...'],
 'star': ['.Y.', 'YIY', '.Y.'],
 'cloud': ['......IIII........', '....IIIIIIII.III..', '..IIIIIIIIIIIIIII.', '.IIIIIIIIIIIIIIIII',
           'IIIIIIIIIIIIIIIIII', '.BBBBBBBBBBBBBBBB.'],
 'tree': ['.....KKKKK.....', '...KKOOOOOKK...', '..KOOYYOOOOOK..', '.KOOYYOOOOOOOK.', '.KOYYOOOOOYOOK.',
          'KOOOOOOOOYYOOOK', 'KOOOOOOOOOOOOOK', 'KOOYOOOOOOOOWOK', 'KOOOOOOOOOOWWOK', '.KOOOOOOOWWOOK.',
          '.KOWOOOOOOOWOK.', '..KKOOWWOOOKK..', '....KKKWKKK....', '......KWK......', '......KWK......',
          '......KWK......', '.....KWWWK.....'],
 'pine': ['....K....', '...KYK...', '..KOOOK..', '..KOYOK..', '.KOOOOOK.', '..KOOOK..', '.KOYOOOK.',
          'KOOOOOYOK', '.KOOOOOK.', 'KOOOYOOOK', 'KKKKWKKKK', '...KWK...', '...KWK...'],
 'flowerY': ['.YYY.', 'YYOYY', '.YYY.', '..W..', '.WW..', '..W..', '..W..'],
 'flowerR': ['.R.R.', 'RRYRR', '.RRR.', '..W..', '..WW.', '..W..', '..W..'],
 'mail': ['KKKKKKKKKKK', 'KIKIIIIIKIK', 'KIIKIIIKIIK', 'KIIIKRKIIIK', 'KIIIIRIIIIK', 'KIIIIIIIIIK', 'KKKKKKKKKKK'],
 'mush': ['..KKKK..', '.KRRIRK.', 'KRIRRRRK', 'KRRRRIRK', 'KKKKKKKK', '..KBBK..', '..KBBK..', '..KKKK..'],
 'icoStory': ['.KKKKKKKKK....', '.KIIIIIIIK....', 'KKIBBBBBIK....', '.KIIIIIIIK..K.', 'KKIBBBBIIK.KOK', '.KIIIIIIIKKOK.', 'KKIBBBIIIKOK..', '.KIIIIIIKOK...', 'KKIBBIIKWK....', '.KIIIIIKKK....', '.KKKKKKKKK....'],
 'icoAsk': ['..KKKKKKKKK..', '.KIIIIIIIIIK.', 'KIIIIOOOIIIIK', 'KIIIOIIIOIIIK', 'KIIIIIIIOIIIK', 'KIIIIIOOIIIIK', 'KIIIIIOIIIIIK', 'KIIIIIIIIIIIK', 'KIIIIIOIIIIIK', '.KIIIIIIIIIK.', '..KKKIKKKKK..', '....KIK......', '....KK.......'],
 'icoSend': ['............KK', '..........KKIK', '........KKIIK.', '......KKIIIIK.', '....KKIIIIBK..', '..KKIIIIIBBK..', 'KKIIIIIIBBK...', '.KKKKIIBBBK...', '.....KIBBK....', '.....KBBK.....', '......KK......'],
 'icoResult': ['.KKKKKKKKKK.', 'KYKYYYYYYKYK', 'KYKYYIYYYKYK', '.KKYYIYYYKK.', '..KYYYYYYK..', '...KYYYYK...', '....KYYK....', '.....KK.....', '....KOOK....', '...KKKKKK...', '...KOOOOK...', '...KKKKKK...'],
 'gift': ['...K.K...', '..KYKYK..', 'KKKKYKKKK', 'KOOOYOOOK', 'KKKKYKKKK', 'KOOOYOOOK', 'KOOOYOOOK', 'KKKKKKKKK'],
}
random.seed(8)
g = []
for y in range(6):
    r = ''
    for x in range(16):
        if y == 0: r += random.choice('OOYY.')
        elif y == 1: r += random.choice('OOOYW')
        else: r += random.choice('WWWWWWKBO' if y < 4 else 'WWWWKKKWB')
    g.append(r)
ART['ground'] = g

css = []
for k, rows in ART.items():
    uri, w, h = png(rows)
    if k == 'ground':
        css.append(f'.ground{{background:url({uri}) 0 0/{w*4}px {h*4}px repeat-x;height:{h*4}px}}')
    else:
        css.append(f'.d.{k}{{background:url({uri}) 0 0/100% 100% no-repeat;width:calc({w}px*var(--s,4));height:calc({h}px*var(--s,4))}}')
CSS = ''.join(css)

SCENE = '''<div class="scene" aria-hidden="true">
<i class="d moon" style="--s:5;left:6%;top:5%"></i>
<i class="d cloud c1" style="--s:5;top:9%"></i><i class="d cloud c2" style="--s:4;top:24%"></i><i class="d cloud c3" style="--s:3;top:40%"></i>
<i class="d spark tw" style="--s:4;left:78%;top:7%"></i><i class="d spark tw" style="--s:3;left:30%;top:16%;animation-delay:.7s"></i>
<i class="d spark tw" style="--s:3;left:88%;top:33%;animation-delay:1.3s"></i><i class="d spark tw" style="--s:3;left:4%;top:48%;animation-delay:.4s"></i>
<i class="d star tw" style="--s:4;left:55%;top:4%;animation-delay:.2s"></i><i class="d star tw" style="--s:4;left:15%;top:30%;animation-delay:1s"></i>
<i class="d star tw" style="--s:4;left:66%;top:22%;animation-delay:1.6s"></i><i class="d star tw" style="--s:4;left:94%;top:52%;animation-delay:.9s"></i>
<i class="shoot"></i>
<div class="floor"></div>
<i class="d heart up" style="--s:4;left:12%"></i><i class="d heart up" style="--s:3;left:84%;animation-delay:2.5s"></i><i class="d mail up" style="--s:3;left:58%;animation-delay:5s"></i>
<i class="d tree" style="--s:6;left:-14px;bottom:20px"></i><i class="d pine" style="--s:5;left:58px;bottom:20px"></i>
<i class="d pine" style="--s:6;right:-6px;bottom:20px"></i><i class="d tree" style="--s:4;right:44px;bottom:20px"></i>
<i class="d mush" style="--s:4;left:34%;bottom:20px"></i><i class="d gift" style="--s:4;right:30%;bottom:20px"></i>
<i class="d flowerY sway" style="--s:5;left:24%;bottom:20px"></i><i class="d flowerR sway" style="--s:5;left:46%;bottom:20px;animation-delay:.5s"></i>
<i class="d flowerY sway" style="--s:5;left:63%;bottom:20px;animation-delay:.9s"></i><i class="d flowerR sway" style="--s:4;right:24%;bottom:20px;animation-delay:.3s"></i>
<i class="walker"></i>
<div class="ground"></div>
</div>'''

f = 'public/index.html'; s = open(f).read()
s = re.sub(r'/\*DECO\*/.*?/\*/DECO\*/', lambda m: '/*DECO*/' + CSS + '/*/DECO*/', s, flags=re.S)
s = re.sub(r'<!--SCENE-->.*?<!--/SCENE-->', lambda m: '<!--SCENE-->' + SCENE + '<!--/SCENE-->', s, flags=re.S)
open(f, 'w').write(s)
print('ok', len(CSS))
