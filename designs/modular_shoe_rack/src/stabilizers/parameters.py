"""Kit dimensions in mm. Fit allowances are CAD choices."""

from dataclasses import dataclass
from math import isfinite

WIDTH_MIN = 100.0
WIDTH_REFERENCE = 105.0
WIDTH_DEFAULT = WIDTH_REFERENCE
WIDTH_MAX = 110.0
BODY_GROUPS = {
    "RailLocks": tuple("RailLock" + corner for corner in ("FL", "FR", "RL", "RR")),
    "RearBrace": ("RearStabilizer",),
    "StackClips": tuple("StackClip" + corner for corner in ("FL", "FR", "RL", "RR")),
}


@dataclass(frozen=True)
class KitDimensions:
    width: float = WIDTH_DEFAULT
    lock_tongue_height: float = 4.9
    lock_outer_top_offset: float = 5.3
    lock_head_gap: float = 0.10
    lock_opening_gap: float = 0.10
    lock_tongue_inset: float = 0.20
    exterior_projection: float = 3.0
    brace_span_y: float = 214.0
    brace_span_depth: float = 10.0
    brace_span_z: float = 184.0
    brace_span_height: float = 16.0
    brace_grip_heights: tuple = (75.0, 125.0)
    clip_front_start: float = 8.0
    clip_front_end: float = 18.0
    clip_lower_z: float = 164.0
    clip_upper_z: float = 212.0

    def __post_init__(self):
        if not isfinite(self.width) or not WIDTH_MIN <= self.width <= WIDTH_MAX:
            raise ValueError("Shoe width must be finite and between 100 and 110 mm")


LOCK_BACKPLATE_BOTTOM = 16.5
LOCK_SPRING_ROOT_BOTTOM = 33.5
LOCK_SPRING_BOTTOM = 14.0
LOCK_SPRING_WIDTH = 1.5
LOCK_CATCH_HEIGHT = 3.2
LOCK_CATCH_SIDE_CLEARANCE = 0.35
LOCK_CATCH_AXIAL_CLEARANCE = 0.05
LOCK_CATCH_RETURN_OVERLAP = 0.8
LOCK_CATCH_RAMP_RUN = 0.8
LOCK_CATCH_INNER_PROJECTION = 1.55
LOCK_RELEASE_TAB_WIDTH = 1.6
LOCK_DEPTH_STOP_SIDE_CLEARANCE = 0.2


BRACE_GRIP_HEIGHT = 8.0
BRACE_SIDE_CLEARANCE = 0.25
BRACE_REAR_CLEARANCE = 0.25
BRACE_LATCH_AXIAL_CLEARANCE = 0.25
BRACE_INNER_ARM_THICKNESS = 2.0
BRACE_SPRING_WALL = 1.15
BRACE_LATCH_OVERLAP = 0.45
BRACE_LATCH_LEAD_LENGTH = 2.75
BRACE_LATCH_LEAD_TO_TIP = 1.5
BRACE_TAB_TAPER_LENGTH = 1.8
BRACE_INNER_LEAD_LENGTH = 1.5
BRACE_INNER_LEAD_RELIEF = 0.5
BRACE_STOP_WIDTH_INSET = 1.5
BRACE_PAD_ROOT_OVERLAP = 1.0
BRACE_SPRING_ROOT_OVERLAP = 0.4
BRACE_GUSSET_BOTTOM_Z = 171.0
BRACE_GUSSET_RUN = 28.0
BRACE_TIE_GRIP_START = 152.0
BRACE_TIE_GRIP_END = 158.0
BRACE_TIE_GRIP_GAP = 0.12
BRACE_TIE_GRIP_LIP = 1.15
BRACE_TIE_GRIP_LIP_HEIGHT = 1.8
BRACE_TIE_WING_TOE_Y = 163.0
BRACE_TIE_WING_SLOPE_Y = 181.0
BRACE_TIE_WING_LOW_Z = 152.0
BRACE_TIE_WING_HIGH_Z = 159.0
BRACE_TIE_WING_WALL = 1.4
BRACE_TIE_WING_JOIN = 0.2


CLIP_GUIDE_GAP_MM = 0.08
CLIP_HOOK_GAP_MM = 0.12
CLIP_HOOK_THICKNESS_MM = 1.25
CLIP_HOOK_RETURN_MM = 0.95
CLIP_HOOK_REACH_MM = 1.30
CLIP_HOOK_LEAD_MM = 0.64
CLIP_GUIDE_WALL_MM = 1.50
CLIP_GUIDE_REACH_MM = 2.20
CLIP_GUIDE_HEIGHT_MM = 2.50
CLIP_GUIDE_OVERLAP_MM = 1.00
CLIP_INTERFACE_GUIDE_RISE_MM = 1.4
CLIP_RELEASE_OVERLAP_MM = 0.50
CLIP_RELEASE_EXTENSION_MM = 3.00
CLIP_RELEASE_REACH_MM = 6.50
