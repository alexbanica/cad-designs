"""Full-width shoe support with solid headed ends and an open underside."""


def build(d, feature):
    half_breadth = d.rail / 2
    half_neck = d.neck / 2
    left_shoulder = d.inset
    right_shoulder = d.width - left_shoulder
    right_head = d.width - d.head
    outline = [
        (0, -half_breadth),
        (d.head, -half_breadth),
        (d.head, -half_neck),
        (left_shoulder, -half_neck),
        (left_shoulder, -half_breadth),
        (right_shoulder, -half_breadth),
        (right_shoulder, -half_neck),
        (right_head, -half_neck),
        (right_head, -half_breadth),
        (d.width, -half_breadth),
        (d.width, half_breadth),
        (right_head, half_breadth),
        (right_head, half_neck),
        (right_shoulder, half_neck),
        (right_shoulder, half_breadth),
        (left_shoulder, half_breadth),
        (left_shoulder, half_neck),
        (d.head, half_neck),
        (d.head, half_breadth),
        (0, half_breadth),
    ]
    feature("HeadedRailPad", [outline], d.rail)

    channel_half_breadth = half_breadth - d.web
    channel = [
        (left_shoulder, -channel_half_breadth),
        (right_shoulder, -channel_half_breadth),
        (right_shoulder, channel_half_breadth),
        (left_shoulder, channel_half_breadth),
    ]
    feature("UndersideChannelPocket", [channel], d.rail - d.skin, pocket=True)


def section(d):
    """Return the midspan section properties about its horizontal centroidal axis."""
    rib_height = d.rail - d.skin
    skin_area = d.rail * d.skin
    rib_area = d.web * rib_height
    skin_centroid = rib_height + d.skin / 2
    rib_centroid = rib_height / 2
    area = skin_area + 2 * rib_area
    centroid = (skin_area * skin_centroid + 2 * rib_area * rib_centroid) / area

    # Each rectangle contributes its centroidal inertia and its parallel-axis term.
    skin_inertia = d.rail * d.skin**3 / 12 + skin_area * (skin_centroid - centroid)**2
    rib_inertia = d.web * rib_height**3 / 12 + rib_area * (rib_centroid - centroid)**2
    return {
        "area_mm2": area,
        "centroid_z_mm": centroid,
        "inertia_mm4": skin_inertia + 2 * rib_inertia,
    }
