"""Shot list of Renders/cinematic.mp4. Each shot: length in beats (80 beats a minute), weather, clock time from-to, lens,
camera points and look-at points [share of the shot, x, y, z], true pictures to render, exposure offset. Metres, same axes as the map."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CubicSpline
BPM, FPS = 80, 24; BEAT = 60 / BPM


def runpath():
    """first-person rooftop run with two real jumps, straight at the clock tower"""
    x0, y0, a = 99.9, -34.8, math.radians(131); c, s = math.cos(a), math.sin(a); return x0, y0, c, s


SHOTS = [
    dict(name='dawn', beats=9, weather='Sunny', time=(5.05, 5.75), lens=23, keys=10, exp=.25,
         cam=[(0, 78, -78, 27), (.5, 62, -44, 23.5), (1, 47, -14, 21.5)], look=[(0, 5, 70, 38), (.5, 3, 62, 32), (1, 3, 56, 27.5)]),
    dict(name='market', beats=6, weather='Sunny', time=(10.2, 10.6), lens=22, keys=8, exp=0,
         cam=[(0, -45, 16, 14), (.5, -39, 17.5, 8), (1, -33.5, 20.5, 4.2)], look=[(0, -20, 38, 5), (.5, -20, 38, 5), (1, -21, 39, 6.5)]),
    dict(name='canal', beats=6, weather='Sunny', time=(9.0, 9.03), lens=20, keys=10, exp=.1,
         cam=[(0, -75, -8.2, -.75), (.5, -89.5, -8.7, -.55), (1, -104, -8.6, .1)], look=[(0, -125, -7.6, 4.5), (.5, -140, -7, 5), (1, -155, -6.2, 6.5)]),
    dict(name='rain', beats=6, weather='Rain', time=(17.4, 17.5), lens=24, keys=9, exp=.35,
         cam=[(0, -7.0, 112.5, 1.0), (.5, -7.5, 116.7, 1.25), (1, -8.0, 121, 1.7)], look=[(0, -10, 145, 3.8), (.5, -10.5, 152, 4.2), (1, -11.5, 160, 5)]),
    dict(name='gate', beats=6, weather='Sunny', time=(18.0, 18.2), lens=17, keys=8, exp=.0,
         cam=[(0, 216, -27, 1.6), (.5, 216.5, -23, 5.0), (1, 218, -19, 10.5)], look=[(0, 250, -4, 15), (.5, 250, -3, 21), (1, 250, -2, 26)]),
    dict(name='run', beats=6, weather='Sunny', time=(18.45, 18.5), lens=17, keys=19, exp=.35, run=True),
    dict(name='dusk', beats=9, weather='Sunny', time=(18.7, 20.6), lens=19, keys=13, exp=.15,
         cam=[(0, -4.2, 9, 3.0), (.5, -4.8, 15.5, 5.2), (1, -5.6, 23, 8.6)], look=[(0, -8, 60, 14), (.5, -6, 60, 16), (1, -3, 57, 18)]),
    dict(name='finale', beats=12, weather='Sunny', time=(21.4, 21.9), lens=22, keys=11, exp=.3,
         cam=[(0, 40, -22, 19.5), (.5, 52, -46, 24), (1, 68, -80, 33)], look=[(0, 3, 58, 27.5), (.5, 4, 62, 32), (1, 6, 74, 42)]),
]


def camera(sh, u):
    """camera position, look-at point and roll in degrees at share u (0 to 1) of a shot"""
    if sh.get('run'):
        x0, y0, c, s = runpath(); d, z, pitch, side, roll = RUN(u); p = np.array((x0 + c * d - s * side, y0 + s * d + c * side, z)); return p, p + np.array((c, s, pitch)) * 20, roll
    e = u; out = []
    for k in ('cam', 'look'):
        P = np.array(sh[k], float); out.append(np.array([PchipInterpolator(P[:, 0], P[:, i])(e) if len(P) < 3 else CubicSpline(P[:, 0], P[:, i])(e) for i in (1, 2, 3)]))
    return out[0], out[1], 0.0


# the run, measured in the height map of test_roofs.py: roof start, roof height; and gap start, gap end, height before, height after
ROOFS = [(0, 13.1), (15.5, 13.0), (20.5, 12.8)]; GAPS = [(13.0, 15.5, 13.1, 13.0), (18.5, 20.5, 13.0, 12.8)]


def RUN(u):
    V, G, EYE = 7.5, 15.0, 1.65; d = 1.6 + V * u * 6 * BEAT; air = 0.0; z = None
    for a, b, za, zb in GAPS:
        t0, t1 = a - .95, b + .75; T = (t1 - t0) / V
        if t0 <= d <= t1: t = (d - t0) / V; z = za + (zb - za + .5 * G * T * T) / T * t - .5 * G * t * t + EYE; air = math.sin(math.pi * t / T)
    ph = d / 1.6 * math.pi; land = sum(-.34 * math.exp(-(d - b - .75) / .9) * (1 - math.exp(-(d - b - .75) / .2)) for a, b, *_ in GAPS if d > b + .75)
    if z is None: z = [h for x, h in ROOFS if x - .1 <= d][-1] + EYE + .05 * (1 - abs(math.cos(ph))) + land
    return d, z, .0 - .09 * air, .04 * math.sin(ph), .9 * math.sin(ph) - 1.5 * air
