#!/usr/bin/env python3
"""A "Vonyat" képcsomag (Google Drive) átalakítása a játék számára.

Futtatás:  python3 tools/kepek.py <a letöltött képek mappája>
Kimenet:   kepek/*.webp, az index.html PHOTO és FOTO táblája és az sw.js KEPEK listája
           (a /*kepek*/ ... /*/kepek*/ jelölők között).

A mérések (kerekek, ajtók, ablakok, kémény) a kivágott, a játék menetirányába fordított
képen, pixelben értendők; az eszköz méterre számolja át őket.
"""
import json, os, re, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')
PPM = 56            # px / m, mint a rajzolt járműveknél (VK)
Q = 82              # WebP minőség

# kulcs: (forrásfájl, tükrözés, hossz m, magasság m vagy None = a kép arányából, további mérések)
VEH = {
  'metro': ('01_81-717_metrokocsi.png', 0, 19.6, None, dict(
      w=[(176, 263, 34), (338, 263, 34), (1140, 263, 34), (1304, 263, 34)],
      doors=[(222, 107), (564, 107), (906, 107), (1249, 107)], dT=52, dB=210,
      wins=[(64, 108), (175, 210), (232, 268), (333, 453), (517, 552), (574, 610), (676, 796),
            (860, 895), (917, 953), (1018, 1138), (1203, 1238), (1260, 1296), (1365, 1410)], wT=55, wB=126,
      tail=[205, 25])),
  'bhv': ('06_Bhv_szemelykocsi.png', 0, 24.5, 4.35, dict(
      w=[(178, 302, 32), (350, 302, 32), (1104, 302, 32), (1276, 302, 32)],
      doors=[(78, 60), (1373, 57)], dT=78, dB=245,
      wins=[(63, 95), (138, 188), (220, 300), (337, 417), (453, 533), (570, 650), (687, 767), (803, 883),
            (919, 999), (1036, 1116), (1152, 1232), (1265, 1313), (1358, 1390)], wT=88, wB=158)),
  'bzmot': ('07_Bzmot_motorkocsi.png', 0, 14, None, dict(
      w=[(336, 360, 56), (1106, 360, 56)],
      doors=[(215, 94), (1230, 90)], dT=68, dB=300,
      wins=[(188, 240), (290, 418), (437, 565), (584, 712), (731, 859), (878, 1006), (1026, 1154), (1205, 1257)], wT=86, wB=180,
      board=(677, 245, 90, 27), exh=(340, 8))),
  'btx': ('08_Bzx_potkocsi.png', 0, 14, None, dict(
      w=[(300, 318, 45), (995, 318, 45)],
      doors=[(181, 82), (1116, 82)], dT=62, dB=290,
      wins=[(155, 202), (245, 365), (383, 501), (520, 640), (657, 776), (794, 914), (931, 1051), (1095, 1140)], wT=80, wB=166)),
  'v43': ('05_V43_Szili_villamosmozdony.png', 0, 15.7, None, dict(w=[(200, 548, 50), (430, 548, 50), (1025, 548, 50), (1250, 548, 50)])),
  'm41': ('02_M41_Csorgo_dizelmozdony.png', 0, 15.5, None, dict(w=[(215, 381, 56), (440, 381, 56), (982, 381, 56), (1210, 381, 56)], exh=(820, 2))),
  'm44': ('09_M44_Bobo_tolatomozdony.png', 0, 11.3, None, dict(w=[(200, 414, 61), (446, 414, 61), (843, 414, 61), (1080, 414, 61)], exh=(375, 55))),
  'eas1': ('10_Fas_teherkocsi_szen.png', 0, 14, None, dict(w=[(160, 358, 52), (354, 358, 52), (1056, 358, 52), (1250, 358, 52)])),
  'eas2': ('11_Fas_teherkocsi_ures.png', 0, 14, None, dict(w=[(168, 322, 50), (358, 322, 50), (1062, 322, 50), (1254, 322, 50)])),
  'zaes1': ('12_Zaes_tartalykocsi_fekete.png', 0, 12.6, None, dict(w=[(204, 500, 60), (456, 500, 60), (992, 500, 60), (1244, 500, 60)])),
  'zaes2': ('13_Zaes_tartalykocsi_szurke.png', 0, 12.6, None, dict(w=[(208, 512, 62), (464, 512, 62), (980, 512, 62), (1238, 512, 62)])),
  'gbs1': ('14_Gbs_fedett_teherkocsi.png', 0, 14, None, dict(w=[(332, 408, 55), (1108, 408, 55)])),
  'eu': ('25_Eu_gozmozdony.png', 1, 11.6, None, dict(w=[(382, 506, 75), (552, 506, 75), (720, 506, 75), (893, 506, 75), (1064, 506, 75)], drive=1, exh=(1170, 5))),
  'eu_t': ('26_Eu_szerkocsi.png', 0, 8.4, None, dict(w=[(222, 482, 66), (476, 482, 66), (770, 482, 66), (1028, 482, 66)])),
  'tep': ('27_Tyeplushka_vagon.png', 0, 7.6, None, dict(w=[(300, 512, 67), (988, 512, 67)])),
  'sovo': ('28_Szovjet_nyitott_kocsi.png', 0, 7.4, None, dict(w=[(312, 348, 69), (926, 348, 69)])),
  'm424': ('29_MAV_424_Bivaly_gozmozdony.png', 1, 13.6, None, dict(w=[(255, 432, 82), (443, 432, 82), (630, 432, 82), (820, 432, 82), (988, 464, 56), (1236, 464, 56)], drive=1, exh=(1110, 15))),
  'm424_t': ('30_424_szerkocsi.png', 0, 8.8, None, dict(w=[(218, 525, 68), (460, 525, 68), (730, 525, 68), (972, 525, 68)])),
  'mavg': ('31_MAV_G_fedett_kocsi.png', 0, 8.6, None, dict(w=[(305, 485, 64), (985, 485, 64)])),
  'mavo': ('32_MAV_O_nyitott_kocsi.png', 0, 8.4, None, dict(w=[(336, 360, 64), (918, 360, 64)])),
  'br52': ('33_DR_52_Kriegslok.png', 0, 13.4, None, dict(w=[(372, 396, 70), (532, 396, 70), (692, 396, 70), (852, 396, 70), (1010, 396, 70), (1258, 425, 44)], drive=1, exh=(1105, 30))),
  'br52_t': ('34_DR_52_kadas_szerkocsi.png', 1, 9, None, dict(w=[(244, 524, 62), (488, 524, 62), (788, 524, 62), (1034, 524, 62)])),
}
# a homlokfények helye: [távolság a jármű elejétől, magasság a sín felett] méterben (az első adja a fénycsóvát)
HEAD = {
  'm41': [(.36, 2.29), (.36, 1.91)], 'm44': [(.41, 1.64)], 'v43': [(.78, 4.1), (.55, 1.64)],
  'bzmot': [(.67, 3.6), (.56, 1.87)], 'btx': [(.57, 3.62), (.53, 1.78)],
  'eu': [(.96, 3.8), (.64, 1.62)], 'm424': [(1.68, 4.59), (.70, 1.87)], 'br52': [(1.48, 3.6), (.69, 1.62)],
}
# gőzmozdonyok hajtóműve, méterben (x a kép bal szélétől, y a kép tetejétől):
# cyl: a henger hátsó fedele, py: a dugattyú tengelye, cr: forgattyúsugár, main: a hajtott kerék sorszáma,
# guide: a keresztfej-vezeték eleje.  A képről a rudakat eltávolítjuk, a játék mozgatva rajzolja őket.
STEAM = {
  'eu': dict(cyl=9.2, py=3.8, cr=.35, main=2, guide=7.3, link=(7.25, 3.5)),
  'm424': dict(cyl=10.0, py=3.85, cr=.33, main=2, guide=8.6, link=(7.55, 3.45)),
  'br52': dict(cyl=10.1, py=3.55, cr=.33, main=2, guide=9.0, link=(8.3, 3.15)),
}

def spokes(a):
    """A kerék küllőinek száma a gyűrű menti fényesség periodicitásából."""
    import numpy as np
    R = a.shape[0] / 2; g = a[..., :3].mean(2); n = 720; prof = np.zeros(n)
    for f in (.5, .6, .7):
        t = np.arange(n) / n * 2 * np.pi
        prof += g[(R + np.sin(t) * R * f).astype(int), (R + np.cos(t) * R * f).astype(int)]
    sp = np.abs(np.fft.rfft(prof - prof.mean()))
    return int(np.argmax(sp[8:25]) + 8)

def clean_wheel(im, wheels, R):
    """Rudak nélküli hajtókerék: a küllőszög szerinti elforgatott másolatok mediánja, az összes hajtókerékből."""
    import numpy as np
    stack = []; Ri = int(round(R))
    for cx, cy in wheels:
        c = im.crop((round(cx) - Ri, round(cy) - Ri, round(cx) + Ri, round(cy) + Ri))
        n = spokes(np.array(c).astype(float))
        stack += [np.array(c.rotate(360 * k / n, Image.BICUBIC)) for k in range(n)]
    m = np.median(np.array(stack), axis=0).astype('uint8')
    yy, xx = np.mgrid[:m.shape[0], :m.shape[1]]
    m[..., 3] = np.where((xx - Ri + .5) ** 2 + (yy - Ri + .5) ** 2 <= (Ri - .5) ** 2, 255, 0)
    return Image.fromarray(m)

def steam_gear(k, im, o):
    """A hajtómű rudjainak eltávolítása a képről (inpaint) és a tiszta kerék elmentése."""
    import numpy as np, cv2
    g = STEAM[k]; drv = [w for w in o['w'] if abs(w[2] - o['dr']) < .01]; R = drv[0][2] * PPM
    wh = clean_wheel(im, [(x * PPM, y * PPM) for x, y, _ in drv], R); save(wh, k + '_kerek')
    # az ellensúly színe: a küllők (vöröses képpontok) mediánja
    q = np.array(wh).astype(float); n = q.shape[0]; yy, xx = np.mgrid[:n, :n]
    d = np.hypot(xx - n / 2 + .5, yy - n / 2 + .5) / (n / 2)
    red = (d > .3) & (d < .8) & (q[..., 0] > q[..., 1] * 1.4) & (q[..., 0] > 70)
    cw = '#%02x%02x%02x' % tuple(int(np.median(q[..., i][red])) for i in range(3))
    a = np.array(im); mask = np.zeros(a.shape[:2], 'uint8')
    x0, x1 = int((drv[0][0] - drv[0][2] - .05) * PPM), int(g['cyl'] * PPM)
    y0, y1 = int((g['py'] - .2) * PPM), int((drv[0][1] + .32) * PPM)
    # az utolsó hajtókerék előtt csak a dugattyúrúd sávja (a futókerék felső fele megmarad)
    xa, yb = int((drv[-1][0] + drv[-1][2]) * PPM), int((g['py'] + .18) * PPM)
    mask[y0:y1, x0:xa] = 255; mask[y0:yb, xa:x1] = 255
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mask, 6, cv2.INPAINT_TELEA)
    al = cv2.inpaint(np.ascontiguousarray(a[..., 3]), mask, 6, cv2.INPAINT_TELEA)
    main = drv[g['main']]
    o['rod'] = dict(g, L=round((g['guide'] + g['cyl']) / 2 - main[0], 3), drive=[w[0] for w in drv], ay=drv[0][1], cw=cw,
                    wheel=f'kepek/{k}_kerek.webp')
    return Image.fromarray(np.dstack([rgb, al]))

# a "Tyepluska" képe mindkét tyepluska-kocsié
ALIAS = {'tep2': 'tep'}

# épületek, táj, emberek, autók: kulcs -> (forrás, kivágás (x0, y0, x1, y1) vagy None = alfa-befoglaló,
# kimeneti szélesség px, további mérések a forrásképen px-ben).  A JSON-ban minden méret a kimeneti képen, px-ben.
FOTO = {
  'allomas': ('35_Felveteli_epulet_v2.png', None, 1100, dict(wall=(76, 1268, 712),
      wins=[(168, 338, 236, 442), (350, 338, 418, 442), (893, 338, 961, 442),
            (168, 535, 236, 638), (350, 535, 418, 638), (893, 535, 961, 638), (1075, 535, 1143, 638),
            (530, 482, 600, 520), (710, 482, 780, 520)])),
  'teher': ('15_Teherallomas_felveteli_epulet.png', None, 1100, dict(wall=(92, 1252, 700),
      wins=[(208, 330, 275, 437), (380, 330, 447, 437), (895, 330, 962, 437),
            (208, 527, 275, 633), (380, 527, 447, 633), (895, 527, 962, 633), (1068, 527, 1135, 633),
            (552, 470, 620, 515), (724, 470, 792, 515)])),
  # metrófal: szürke, a játék állomásszínével szorozva; a vonalcsík a vonal színét kapja
  'metrofal': ('36_Metroallomas_falreszlet_v2.png', (0, 91, 1344, 740), 1344, dict(gray=1, stripe=(212, 235), base=650)),
  'haz': ('16_Falusi_haz.png', None, 560, {}),
  'templom': ('17_Falusi_templom.png', None, 420, {}),
  'berhaz': ('18_Varosi_berhaz.png', None, 560, {}),
  'csarnok': ('19_Varosi_haz_csarnokkal.png', None, 760, {}),
  'remiz': ('20_Futohaz_remiz.png', None, 900, {}),
  'fahaz': ('21_Belarusz_fahaz.png', None, 520, {}),
  'kemenyek': ('22_Leegett_falu_kemenyei.png', None, 640, {}),
  'hid': ('23_Deli_osszekoto_vasuti_hid.png', (105, 140, 1392, 378), 1287, dict(deck=337)),
  'piller': ('23_Deli_osszekoto_vasuti_hid.png', (708, 378, 790, 526), 82, {}),
  'latkep': ('24_Pesti_ipari_latkep.png', (0, 222, 1493, 390), 1493, {}),
  'rendezo': ('24_Pesti_ipari_latkep.png', (0, 400, 1493, 560), 1493, {}),
  'skoda': ('39_Skoda_Felicia_kombi.png', None, 300, {}),
  'lada': ('40_Lada_2105.png', None, 300, dict(flip=1)),
  # álló emberek: a figurák határai (x) a forrásképen; járás: 6 alak x 4 fázis rácsban
  'allo': ('37_Emberek_allo.png', None, 600, dict(people=[29, 197, 376, 524, 680, 847, 985, 1115, 1310])),
  'jaras': ('42_Karakter_jaras_fazisok.png', (0, 0, 1344, 756), 1344, dict(walk=[(10, 127), (136, 253), (259, 379), (392, 505), (511, 631), (638, 756)])),
}

def figures(im, cuts, ox):
    """Az alfa összefüggő részeit a vágások szerint alakokba sorolja: [x, y, w, h, ax] alakonként (ax: a fej közepe)."""
    import numpy as np, cv2
    a = (np.array(im.getchannel('A')) > 40).astype('uint8')
    n, lab, st, cen = cv2.connectedComponentsWithStats(a)
    out = []
    for i in range(len(cuts) - 1):
        m = np.zeros_like(a)
        for c in range(1, n):
            if cuts[i] <= cen[c][0] + ox < cuts[i + 1]: m |= (lab == c)
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        head = xs[ys < y0 + (y1 - y0) * .12]
        out.append([int(x0), int(y0), int(x1 - x0), int(y1 - y0), int(round(float(np.median(head))))])
    return out

def foto(k, srcdir):
    f, box, W, m = FOTO[k]
    im = Image.open(os.path.join(srcdir, f)).convert('RGBA')
    if box is None: box = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop(box); x0, y0 = box[0], box[1]
    k2 = W / im.width; Hp = round(im.height * k2)
    o = dict(src=f'kepek/{k}.webp', w=W, h=Hp)
    r = lambda v: round(v * k2, 1)
    if 'people' in m:
        o['f'] = [[r(x), r(y), r(w), r(h), r(ax)] for x, y, w, h, ax in figures(im, m['people'], x0)]
    if 'walk' in m:
        # a képen minden sor alatt vékony talajvonal fut: azt kivesszük
        import numpy as np
        A = np.array(im.getchannel('A')); A[(A > 8).sum(1) > im.width * .4] = 0; im.putalpha(Image.fromarray(A))
        a = A > 40; o['f'] = []
        for ya, yb in m['walk']:
            row = []
            for c in range(4):
                xa, xb = c * im.width // 4, (c + 1) * im.width // 4
                ys, xs = np.nonzero(a[ya:yb, xa:xb]); ys = ys + ya; xs = xs + xa
                head = xs[ys < ys.min() + (ys.max() - ys.min()) * .12]
                row.append([r(xs.min()), r(ys.min()), r(xs.max() + 1 - xs.min()), r(ys.max() + 1 - ys.min()), r(float(np.median(head)))])
            o['f'].append(row)
    im = im.resize((W, Hp), Image.LANCZOS)
    if m.get('flip'): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if m.get('gray'):
        # szürkeárnyalat, a csempe átlaga ~215 legyen (a szorzás után közel a játék színe)
        import numpy as np
        L = np.array(im.convert('L')).astype(float)
        sa, sb = (m['stripe'][0] - y0) * k2, (m['stripe'][1] - y0) * k2
        tile = np.r_[L[:int(sa)], L[int(sb):int((m['base'] - y0) * k2)]]
        L = np.clip(L * (215 / tile.mean()), 0, 255).astype('uint8')
        im = Image.fromarray(L).convert('RGBA')
        o.update(stripe=[r(m['stripe'][0] - y0), r(m['stripe'][1] - y0)], base=r(m['base'] - y0))
    if 'wall' in m:
        a, b, c = m['wall']; o['wall'] = [r(a - x0), r(b - x0), r(c - y0)]
        o['wins'] = [[r(a - x0), r(b - y0), r(c - a), r(d - b)] for a, b, c, d in m['wins']]
    if 'deck' in m: o['deck'] = r(m['deck'] - y0)
    save(im, k)
    return o

def crop(src, flip):
    im = Image.open(src).convert('RGBA')
    a = im.getchannel('A').point(lambda v: 255 if v > 40 else 0)
    im = im.crop(a.getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def save(im, name):
    im.save(os.path.join(ROOT, 'kepek', name + '.webp'), 'WEBP', quality=Q, method=6)

def vehicle(k, srcdir):
    f, flip, L, H, m = VEH[k]
    im = crop(os.path.join(srcdir, f), flip)
    cw, ch = im.size
    if H is None: H = round(L * ch / cw, 3)
    W, Hp = round(L * PPM), round(H * PPM)
    sx, sy = L / cw, H / ch                      # m / forráspixel
    im = im.resize((W, Hp), Image.LANCZOS)
    # ablaküveg: félig átlátszó, hogy mögötte látsszon a rajzolt utastér
    if 'wins' in m:
        a = im.getchannel('A'); px = a.load(); k2 = W / cw
        for x0, x1 in m['wins']:
            for x in range(int(x0 * k2) + 2, int(x1 * k2) - 1):
                for y in range(int(m['wT'] * Hp / ch) + 2, int(m['wB'] * Hp / ch) - 1):
                    px[x, y] = min(px[x, y], 70)
        im.putalpha(a)
    r = lambda v: round(v, 3)
    o = dict(src=f'kepek/{k}.webp', L=L, H=H,
             w=[[r(x * sx), r(y * sy), r(rr * sx)] for x, y, rr in m['w']])
    if 'doors' in m:
        o.update(doors=[[r(c * sx), r(w * sx)] for c, w in m['doors']], dT=r(m['dT'] * sy), dB=r(m['dB'] * sy))
    if 'wins' in m:
        o.update(wins=[[r(a * sx), r(b * sx)] for a, b in m['wins']], wT=r(m['wT'] * sy), wB=r(m['wB'] * sy))
    if 'board' in m:
        x, y, w, h = m['board']; o['board'] = [r(x * sx), r(y * sy), r(w * sx), r(h * sy)]
    if 'exh' in m:
        x, y = m['exh']; o['exh'] = [r(x * sx), r(H - y * sy)]
    if 'tail' in m:
        o['tail'] = [r(H - y * sy) for y in m['tail']]
    if m.get('drive'):
        o['dr'] = r(m['w'][0][2] * sx)
    if k in HEAD:
        o['head'] = [list(h) for h in HEAD[k]]
    if k in STEAM:
        im = steam_gear(k, im, o)
    save(im, k)
    return o

def main():
    srcdir = sys.argv[1]
    os.makedirs(os.path.join(ROOT, 'kepek'), exist_ok=True)
    photo = {}
    for k in VEH:
        photo[k] = vehicle(k, srcdir); print(k, photo[k]['L'], photo[k]['H'])
    for k, v in ALIAS.items(): photo[k] = photo[v]
    fo = {k: foto(k, srcdir) for k in FOTO}
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    for mark, data in (('kepek', photo), ('foto', fo)):
        js = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
        s, n = re.subn(r'/\*%s\*/.*?/\*/%s\*/' % (mark, mark), lambda _: '/*%s*/' % mark + js + '/*/%s*/' % mark, s, flags=re.S)
        if n != 1: sys.exit('nincs %s jelölő az index.html-ben' % mark)
    open(p, 'w', encoding='utf-8').write(s)
    # a service worker gyorsítótára: minden kép offline is elérhető
    p = os.path.join(ROOT, 'sw.js'); s = open(p, encoding='utf-8').read()
    files = sorted(f for f in os.listdir(os.path.join(ROOT, 'kepek')) if f.endswith('.webp'))
    s2, n = re.subn(r'/\*kepek\*/.*?/\*/kepek\*/', lambda _: '/*kepek*/' + json.dumps(files) + '/*/kepek*/', s, flags=re.S)
    if n != 1: sys.exit('nincs KEPEK jelölő az sw.js-ben')
    open(p, 'w', encoding='utf-8').write(s2)

if __name__ == '__main__':
    main()
