"""One level, dimensions in mm. EU 42 is a target, all dimensions are CAD choices."""
from dataclasses import dataclass
from math import isfinite

SHOE_WIDTH = 115.0
LIGHT = 1.6
HEAVY = 2.0
BODIES = ("FrameLeft", "FrameRight", "RailFront", "RailRear")
LENGTH_TOL = 0.01
VOLUME_REL = 0.0001
INTERFERENCE = 0.001
MESH_TOL = 0.1
BED = 256
LAYER = 0.2
DECK_CM3 = 172.5
DENSITY = 1.24
SHOE_GRAMS = 500
MAX_LEVELS = 5


@dataclass(frozen=True)
class Dimensions:
    shoe: float = SHOE_WIDTH
    web: float = LIGHT
    length: float = 300
    height: float = 135
    gap: float = 10
    margin: float = 5
    side: float = 14
    depth: float = 230
    pitch: float = 170
    sole: float = 32
    front: float = 30
    rail: float = 20  # square outer section
    skin: float = 2
    head: float = 3.75  # axial length, flush with outer wall
    neck: float = 12  # transverse breadth
    drop: float = 5
    play: float = 0.25
    foot: float = 44
    seat_top: float = 42
    post: float = 6
    tie_lift: float = 4
    key_center: float = 10
    key_x: float = 8
    key_y: float = 12
    key_z: float = 6
    lead: float = 1
    socket: float = 6.5

    @property
    def clear(self):
        return 2 * self.shoe + self.gap + 2 * self.margin

    @property
    def width(self):
        return self.clear + 2 * self.side

    @property
    def seats(self):
        return self.front, self.depth - self.front

    @property
    def keys(self):
        return self.key_center, self.depth - self.key_center

    @property
    def bottom(self):
        return self.sole - self.rail

    @property
    def rebate(self):
        return self.head + self.play

    @property
    def entry(self):
        return self.bottom + self.drop + self.play

    @property
    def inset(self):
        return self.side + self.play

    @property
    def overlap(self):
        return (self.rail - self.neck) / 2 - self.play

    def __post_init__(self):
        if not (isfinite(self.shoe) and 110 <= self.shoe <= 115
                and self.web in (LIGHT, HEAVY)):
            raise ValueError("Shoe width must be 110–115 mm and web 1.6 or 2 mm")
        if not (self.clear == 2 * self.shoe + 20 and self.side == 14
                and self.pitch - self.rail >= self.height + 15
                and self.bottom >= 12 and 12 <= self.rail <= 20
                and 0 < 2 * self.web < self.rail and 0 < self.skin < self.rail
                and self.overlap >= 2 and self.drop >= 5 and self.play == 0.25
                and 0 < self.head < self.rebate < self.side
                and self.seat_top - self.entry - self.rail - self.play >= 4
                and self.foot - self.front - self.rail / 2 - self.play >= 3
                and self.front - self.rail / 2 - self.key_center - self.key_y / 2
                - 2 * self.play >= 3
                and self.socket > self.key_z > self.lead > 0
                and self.side - self.key_x - self.play >= 5):
            raise ValueError("Incompatible fit, seat or stacking dimensions")
