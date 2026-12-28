"""Draws Renders/route_map.png from the test data: which roofs join up, streets, stairs and every story point with its number. Needs the files written by test_roofs.py and test_streets.py."""
import json, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.environ.get('D5_TMP', '/tmp'); Z = np.load(f'{TMP}/roofs.npz'); S = np.load(f'{TMP}/streets.npz'); D = json.load(open(f'{ROOT}/Data/placements.json')); K = 4.0; N = int(500 * K); X0 = 60; Y0 = 150
up = lambda a: np.asarray(Image.fromarray(a.astype(np.uint8) * 255).resize((N, N), Image.NEAREST)) > 127
road, walk, on, roof = up(S['floor']), up(S['R']), up(Z['on']), up(Z['roof']); im = np.zeros((N, N, 3), np.uint8); im[:] = (58, 62, 70); im[walk] = (226, 214, 190); im[roof] = (150, 146, 140); im[on & roof] = (112, 152, 128)
yy, xx = np.mgrid[0:N, 0:N]; wx, wy = xx / K - 250, yy / K - 250; cv = np.abs(wy - 8 * np.sin(2 * math.pi * (wx - 4 * np.sin(2 * math.pi * wy / 300)) / 380) * (1 - np.clip((wx - 175) / 65, 0, 1) ** 2 * (3 - 2 * np.clip((wx - 175) / 65, 0, 1)))) < 5; im[cv & ~walk & ~roof] = (72, 124, 146)
own = up(np.zeros_like(Z['own'], bool)); edge = np.asarray(Image.fromarray(Z['own'].astype(np.int32)).resize((N, N), Image.NEAREST)); e = (edge != np.roll(edge, 1, 0)) | (edge != np.roll(edge, 1, 1)); im[e & roof] = (74, 92, 82)
W, H = N + 60 + 960, N + 210; P = Image.new('RGB', (W, H), (246, 242, 232)); P.paste(Image.fromarray(im[::-1]), (X0, Y0)); g = ImageDraw.Draw(P)
def font(s, b=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % ('Bold' if b else 'Regular')):
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default(s)
px = lambda x, y: (X0 + (x + 250) * K, Y0 + N - (y + 250) * K); ink = (38, 34, 30)
g.text((X0, 36), 'District 5: route map', font=font(54), fill=ink); g.text((X0, 104), 'North is up. The map is 500 m across. Green roofs join into one running and jumping network (1.5 m up, 5.5 m across).', font=font(24, False), fill=ink)
for p in D['placements']:
    if p['model'] in ('SM_Stair_A', 'SM_Stair_B', 'SM_Stair_C'): x, y = px(*p['loc'][:2]); g.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(240, 180, 40), outline=ink, width=2)
G = {}; col = lambda i: (178, 48, 38) if i[0] == 'S' and i[1:].isdigit() else (40, 88, 150) if i.startswith('SHOP') else (120, 70, 140) if i.startswith('HOME') or i == 'BOY_HOME' else (60, 110, 60) if i.startswith('ROOF') else (90, 80, 70)
A = [a for a in D['anchors'] if a['id'] not in ('AIRSHIP_ROUTE',)]; put = []; rows = []
order = sorted(A, key=lambda a: ({'S': 0, 'B': 1, 'S_': 2}.get(a['id'][0] if a['id'][1:].isdigit() else 'x', 3), a['id'] if a['id'][1:].isdigit() else {'S': 'a', 'H': 'b', 'B': 'c', 'R': 'd', 'C': 'e'}[a['id'][0]] + a['id'], a['name'])); num = {id(a): k + 1 for k, a in enumerate(order)}
for a in order:
    x, y = px(*a['loc'][:2]); cx, cy = x, y
    for r in range(0, 200, 6):                                               # slide the badge until it is clear of the others
        c = [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 1 if r == 0 else 16, endpoint=False)]; c = [q for q in c if all((q[0] - u) ** 2 + (q[1] - v) ** 2 > 33 ** 2 for u, v in put) and X0 + 16 < q[0] < X0 + N - 16 and Y0 + 16 < q[1] < Y0 + N - 16]
        if c: cx, cy = c[0]; break
    put.append((cx, cy)); g.line((x, y, cx, cy), fill=ink, width=2); g.ellipse((x - 4, y - 4, x + 4, y + 4), fill=ink); G[id(a)] = (cx, cy)
for a in order: cx, cy = G[id(a)]; g.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=col(a['id']), outline=(255, 255, 255), width=2); g.text((cx, cy), str(num[id(a)]), font=font(17), fill=(255, 255, 255), anchor='mm')
lx = X0 + N + 50; y = Y0; g.text((lx, y - 46), 'Story points', font=font(32), fill=ink); half = (len(order) + 1) // 2
for k, a in enumerate(order):
    x_, y_ = lx + (k // half) * 450, y + (k % half) * 40; g.ellipse((x_, y_, x_ + 30, y_ + 30), fill=col(a['id'])); g.text((x_ + 15, y_ + 15), str(num[id(a)]), font=font(15), fill=(255, 255, 255), anchor='mm'); t = f"{a['id'].replace('_', ' ')}  {a['name']}"; t = t if len(t) < 45 else t[:43] + '…'; g.text((x_ + 40, y_ + 15), t, font=font(16, False), fill=ink, anchor='lm')
y = Y0 + N - 60
for k, (c, t) in enumerate((((112, 152, 128), 'Roof on the network'), ((150, 146, 140), 'Roof surface off the network'), ((226, 214, 190), 'Street a player can reach'), ((72, 124, 146), 'Canal'), ((240, 180, 40), 'Outside stair to the roofs'), ((58, 62, 70), 'Solid or outside'))): u, v = lx + (k % 2) * 450, y - 60 + (k // 2) * 44; g.rectangle((u, v, u + 28, v + 28), fill=c, outline=ink); g.text((u + 40, v + 14), t, font=font(19, False), fill=ink, anchor='lm')
P.save(f'{ROOT}/Renders/route_map.png', optimize=True); print('route map', P.size, len(order), 'points')
