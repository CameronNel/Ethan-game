"""District 5 street plan. Everything is laid out in straight (u, v) metres, then gently bent into world x, y.
u runs west (iron wall) to east (checkpoint wall), v runs south to north, the canal is v = 0."""
import math

PI = math.pi
CANAL, QUAY = 5.0, 14.0                      # half width of the water, building line on the quay
WEST, EAST, SIDE = -250.0, 250.0, 250.0      # inner faces of the iron wall, checkpoint wall and aqueducts
AVENUES = (-130.0, -10.0, 110.0)             # 9 m, carts
LANES = (-190.0, -70.0, 50.0, 165.0)         # 4.5 m
BLOCKS = [(-244.0, -192.25), (-187.75, -134.5), (-125.5, -72.25), (-67.75, -14.5), (-5.5, 47.75), (52.25, 105.5), (114.5, 162.75), (167.25, 237.0)]
DEPTH, ALLEY, STREET = 13.0, 2.5, 5.0
PERIOD = 2 * DEPTH + ALLEY + STREET          # 33.5
ROWS = 14                                    # the last row stands along the perimeter street


def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def fade(u): return 1 - smooth((u - 175) / 65)
def warp(u, v): return u + 4 * math.sin(2 * PI * v / 300), v + 8 * math.sin(2 * PI * u / 380) * fade(u)
def theta(u, v): (x0, y0), (x1, y1) = warp(u - .5, v), warp(u + .5, v); return math.degrees(math.atan2(y1 - y0, x1 - x0))   # direction of the street
def phi(u, v): (x0, y0), (x1, y1) = warp(u, v - .5), warp(u, v + .5); return math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90  # lean of the avenue


def height(v):
    """Ground climbs 0.3 m at each back alley, so streets and their buildings stay level."""
    a = abs(v); h = 0
    for j in range(6): h += .3 * smooth((a - (28.25 + PERIOD * j) + 2.5) / 5)
    return h


def row(k):
    """front line, back line and facing (-1 toward the canal) of building row k, in |v|"""
    j = k // 2
    return (QUAY + PERIOD * j, QUAY + PERIOD * j + DEPTH, -1) if k % 2 == 0 else (QUAY + PERIOD * j + 2 * DEPTH + ALLEY, QUAY + PERIOD * j + DEPTH + ALLEY, 1)


# areas without terraces: (u0, v0, u1, v1), v signed
ZONES = dict(clinic=(-246, 13, -192, 45), checksquare=(-138.6, 13, -121.4, 28), plaza=(-68, 13, 28.4, 45), hero_house=(-29.4, 46, -13, 62), hero_tower=(-7, 46, 5.2, 62),
             court=(212, 14, 251, 79), scanner=(212, -79, 251, -13), yard=(191, -146, 251, -79), warehouses=(113, -251, 251, -146))
PLAZA = (-54.75, 14, 15.0, 47.5)
