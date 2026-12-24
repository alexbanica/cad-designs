"""Stack clip contacts in side-local coordinates, mirrored at each corner."""

import FreeCAD as App

from stabilizers.profiles import add_profile


from stabilizers.parameters import (
    CLIP_GUIDE_GAP_MM as GUIDE_GAP_MM,
    CLIP_HOOK_GAP_MM as HOOK_GAP_MM,
    CLIP_HOOK_THICKNESS_MM as HOOK_THICKNESS_MM,
    CLIP_HOOK_RETURN_MM as HOOK_RETURN_MM,
    CLIP_HOOK_REACH_MM as HOOK_REACH_MM,
    CLIP_HOOK_LEAD_MM as HOOK_LEAD_MM,
    CLIP_GUIDE_WALL_MM as GUIDE_WALL_MM,
    CLIP_GUIDE_REACH_MM as GUIDE_REACH_MM,
    CLIP_GUIDE_HEIGHT_MM as GUIDE_HEIGHT_MM,
    CLIP_GUIDE_OVERLAP_MM as GUIDE_OVERLAP_MM,
    CLIP_INTERFACE_GUIDE_RISE_MM as INTERFACE_GUIDE_RISE_MM,
    CLIP_RELEASE_OVERLAP_MM as RELEASE_OVERLAP_MM,
    CLIP_RELEASE_EXTENSION_MM as RELEASE_EXTENSION_MM,
    CLIP_RELEASE_REACH_MM as RELEASE_REACH_MM,
)


def build(body, rack, kit, corner):
    """Bridge a lower top tie and an upper foot with two opposed hooked ends."""
    if corner not in ("FL", "FR", "RL", "RR"):
        raise ValueError(f"Unknown stack clip corner {corner!r}")
    rear = corner[0] == "R"
    right = corner[1] == "R"
    mirror_x = -1 if right != rear else 1

    outside = -kit.exterior_projection
    face = -GUIDE_GAP_MM
    inside = rack.side + GUIDE_GAP_MM
    tip = rack.side + HOOK_REACH_MM
    guide_start = min(kit.clip_front_start, rack.post + GUIDE_GAP_MM)
    guide_end = kit.clip_front_end
    lower = kit.clip_lower_z - HOOK_GAP_MM
    upper = kit.clip_upper_z + HOOK_GAP_MM
    lower_tip = kit.clip_lower_z + HOOK_RETURN_MM
    upper_tip = kit.clip_upper_z - HOOK_RETURN_MM
    lower_base = lower - HOOK_THICKNESS_MM
    upper_top = upper + HOOK_THICKNESS_MM

    def side_pad(name, profile, start, end):
        # Negative sketch Y maps to upward Z with the pad pointing along Y.
        plane = App.Placement(App.Vector(0, start, 0),
                              App.Rotation(App.Vector(1, 0, 0), -90))
        return add_profile(body, name, [[(mirror_x * x, -z) for x, z in profile]],
                           end - start, plane)

    # The tips wrap behind both frame walls. The sloped noses lead during
    # attachment, while their inner vertical faces retain the installed clip.
    profile = [
        (outside, lower_base), (tip, lower_base), (tip, lower),
        (tip - HOOK_LEAD_MM, lower_tip), (inside, lower_tip),
        (inside, lower), (face, lower), (face, upper),
        (inside, upper), (inside, upper_tip), (tip - HOOK_LEAD_MM, upper_tip),
        (tip, upper), (tip, upper_top), (outside, upper_top),
    ]
    side_pad("ShoulderHooks", profile, guide_start, guide_end)

    # The wrap guides bear on the outside of each corner post in Y. The
    # inward sections of the hooks bear on its opposite side in the opening.
    post_face = -GUIDE_GAP_MM
    post_outside = post_face - GUIDE_WALL_MM
    guide = [
        (outside, post_outside), (GUIDE_REACH_MM, post_outside),
        (GUIDE_REACH_MM, post_face), (face, post_face),
        (face, guide_start + GUIDE_OVERLAP_MM),
        (outside, guide_start + GUIDE_OVERLAP_MM),
    ]
    for name, z in (("LowerPostGuide", kit.clip_lower_z + GUIDE_WALL_MM),
                    ("InterfacePostGuide", rack.pitch + INTERFACE_GUIDE_RISE_MM),
                    ("UpperPostGuide", kit.clip_upper_z - GUIDE_HEIGHT_MM)):
        add_profile(body, name, [[(mirror_x * x, y) for x, y in guide]],
                    GUIDE_HEIGHT_MM, App.Placement(App.Vector(0, 0, z), App.Rotation()))

    # Spread the jaws by their exposed tabs and withdraw straight outwards.
    for name, bottom, top in (("LowerHookRelease", lower_base, lower),
                              ("UpperHookRelease", upper, upper_top)):
        release = [(outside, bottom), (RELEASE_REACH_MM, bottom),
                   (RELEASE_REACH_MM, top), (outside, top)]
        tip_feature = side_pad(name, release, guide_end - RELEASE_OVERLAP_MM,
                               guide_end + RELEASE_EXTENSION_MM)

    body.Placement = App.Placement(
        App.Vector(rack.width if right else 0, rack.depth if rear else 0, 0),
        App.Rotation(App.Vector(0, 0, 1), 180 if rear else 0),
    )
    if right:
        body.setExpression("Placement.Base.x", "Sizing.OverallWidth")
    return tip_feature
