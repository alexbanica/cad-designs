"""One level, dimensions in mm. EU 42 is a target, all dimensions are CAD choices."""
from dataclasses import dataclass
from math import isfinite

SHOE_WIDTH = 105.0
SHOE_MIN = 100.0
SHOE_MAX = 110.0
LIGHT = 1.6
HEAVY = 2.0
SELECTED_WEB = LIGHT
FRAMES = ("FrameLeft", "FrameRight")
RAILS = ("RailFront", "RailRear")
FLOOR = "GridFloor"
BODIES = (*FRAMES, *RAILS, FLOOR)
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
    web: float = SELECTED_WEB
    length: float = 300
    height: float = 135
    gap: float = 5
    margin: float = 2.5
    side: float = 8
    depth: float = 210
    pitch: float = 170
    rail_top: float = 32
    grid_thickness: float = 3
    grid_clearance: float = 0.5
    grid_border: float = 3
    hex_flats: float = 12
    bearing_depth: float = 12
    rib_width: float = 2.4
    rib_height: float = 6
    rib_end_clearance: float = 0.35
    rib_edge_offset: float = 4
    slipper_length: float = 270
    slipper_width: float = 100
    slipper_height: float = 90
    front: float = 30
    rail: float = 20  # square outer section
    skin: float = 2
    head: float = 2.75  # axial length, flush with outer wall
    neck: float = 12  # transverse breadth
    drop: float = 5
    play: float = 0.25
    foot: float = 44
    seat_top: float = 42
    post: float = 6
    tie_lift: float = 4
    key_center: float = 10
    key_x: float = 4.5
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
        return self.rail_top - self.rail

    @property
    def sole(self):
        return self.rail_top + self.grid_thickness

    @property
    def opening(self):
        return self.pitch + self.bottom - self.sole

    @property
    def panel_width(self):
        return self.clear - 2 * self.grid_clearance

    @property
    def rib_centers(self):
        edge = self.rib_edge_offset
        lane = self.shoe / 2 + self.margin - self.grid_clearance
        return edge, lane, self.panel_width / 2, self.panel_width - lane, self.panel_width - edge

    @property
    def rib_run(self):
        front, rear = self.seats
        inset = self.rail / 2 + self.rib_end_clearance
        return front + inset, rear - inset

    @property
    def footwear(self):
        return (
            ("shoe", self.length, self.shoe, self.height),
            ("slipper", self.slipper_length, self.slipper_width, self.slipper_height),
        )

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
        if not (isfinite(self.shoe) and SHOE_MIN <= self.shoe <= SHOE_MAX
                and self.web in (LIGHT, HEAVY)):
            raise ValueError("Shoe width must be 100–110 mm and web 1.6 or 2 mm")
        if not (self.clear == 2 * self.shoe + 10 and self.side == 8
                and self.opening >= self.height + 12
                and self.width <= 246 and self.depth == 210
                and self.grid_thickness == 3 and self.grid_clearance == 0.5
                and self.grid_border >= 3 and self.hex_flats == 12
                and self.bearing_depth == 12 and self.rib_width == 2.4
                and self.rib_height == 6 and self.rib_end_clearance == 0.35
                and self.rib_edge_offset == 4 and self.rib_run[0] < self.rib_run[1]
                and self.bottom >= 12 and 12 <= self.rail <= 20
                and 0 < 2 * self.web < self.rail and 0 < self.skin < self.rail
                and self.overlap >= 2 and self.drop >= 5 and self.play == 0.25
                and 0 < self.head < self.rebate < self.side
                and self.seat_top - self.entry - self.rail - self.play >= 4
                and self.foot - self.front - self.rail / 2 - self.play >= 3
                and self.front - self.rail / 2 - self.key_center - self.key_y / 2
                - 2 * self.play >= 3
                and self.socket > self.key_z > self.lead > 0
                and self.side - self.key_x - self.play >= 3.25):
            raise ValueError("Incompatible fit, seat or stacking dimensions")
