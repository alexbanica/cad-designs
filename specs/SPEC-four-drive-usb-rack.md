# Modular four-drive USB rack with detachable bridge

Status: Approved

Approval: On 2026-12-30 the user replied “approve” to the complete modular
rack specification presented at Checkpoint 02.

## Purpose and scope

Create an editable FreeCAD rack for four enclosed USB-powered 2.5-inch
drives. The owner can place it directly on a shelf or clip it to a removable
bridge over two Seagate desktop drives. The bridge carries the upper rack
on the shelf while leaving an open air gap above the lower drives' vents.

Keep the open four-bay rack, shared HDD wall and upward-facing hub ports
from the selected concept. Add a shelf-supported bridge and replace the
fixed hub clips and end stops with two interchangeable sliding clips. The
owner can change the hub without reprinting the rack or bridge within the
interface limits below. This is a new project under
`designs/four_drive_usb_rack/`. Preserve existing designs and shared CAD
procedures.

## Hardware reference dimensions

The user selected FreeCAD and supplied the [largest portable drive](https://www.mediamarkt.nl/nl/product/_seagate-stkn4000400-expansion-plus-port-4tb-1707244.html),
[hub](https://www.amazon.nl/-/en/dp/B0CPSSD43L) and
[desktop drive](https://www.amazon.nl/-/en/Seagate-Expansion-External-auto-detects-Recovery/dp/B093BVQYYM/)
listings and a photo showing the desktop drives side by side, vents up.
The dimensions below are published enclosure sizes in millimetres. No physical
measurements were supplied. The rack holds complete devices, so internal PCB
dimensions do not enter the design.

| Hardware | Published enclosure dimensions (mm) | Source |
| --- | --- | --- |
| Seagate STKN4000400 Expansion Plus Portable 4 TB | 115.3 × 80 × 20.9 | [MediaMarkt specifications](https://www.mediamarkt.at/de/product/_seagate-stkn4000400-expansion-portable-4000-gb-schwarz-1848346.html) |
| Acer UH501 USB hub, ASIN B0CPSSD43L | 105 × 30 × 9 | [Listing for the exact ASIN](https://www.u-buy.com.au/product/IIRXTD2EG-acer-usb-hub-4-ports-multiple-usb-3-0-hub-usb-data-hub-for-laptop-with-usb-c-power-port-usb-extender-for-a-port-laptop-windows-linux-acer-pc) |
| Two Seagate Expansion Desktop 6 TB STKP6000400, ASIN B093BVQYYM | Each 178.75 long × 41.9 wide × 125 high in the pictured pose | [ASIN to model](https://pricehistory.app/p/seagate-expansion-6tb-external-hard-drive-hdd-rVtn2iQ2), [Seagate data sheet, p. 2](https://www.seagate.com/files/www-content/datasheets/pdfs/expansion-desktop-3-5-DS2063-2-2203-GB-en_EM.pdf#page=2), [installed axes](https://storedvlp.intcomex.com/Product/Detail/535701) |

Use the 178.75 dimension front to back and the 125 dimension vertically.
The photo establishes placement and vent direction. Shelf space, connector
overhang and the actual spacing of the lower drives were not measured.

## Rack behavior and chosen CAD dimensions

X runs across the four drives, Y runs from the hub toward the back and Z points
up. X and Y start at the front left corner of the main rack. All dimensions
below are design choices or derived values in mm unless attributed to hardware.

| Feature | Dimensions and purpose |
| --- | --- |
| Four upright bays | Each opening is 22.5 across X × 81.6 along Y, allowing 0.8 on each side of the centered reference drive. The 115.3 length stands vertically with the USB connector up. |
| Bay spacing | 28 center to center, leaving 5.5 between openings and 7.1 between centered reference drives. |
| Guides | Guide each drive on both sides near the front and rear. Use 3 thick outer guides and 5.5 thick shared dividers, rising 50 above the floor. Each guide extends 16 into the bay from its respective end wall, leaving 49.6 open along each side and 65.3 of the reference drive exposed above the guides. |
| Shared wall | Continue all five front HDD guides into one full-width wall, 3 thick along Y and 26 high above the floor. Its front face at Y = 21.8 backs the hub. Its rear face at Y = 24.8 stops all four drives. |
| Rear drive stop | The stop at the far back of the rack starts at Y = 106.4 and is 3 thick × 8 high above the floor. |
| Acer hub mount | Center the hub across X, with its centerline 17 back from the front edge. Stand it on its long narrow edge, 105 across X × 9 along Y × 30 high. The port face sits 4 above the shared wall. |
| Continuous base | 112.5 wide (four openings, three dividers and two outer guides) × 109.4 deep (21.8 + 3 + 81.6 + 3) × 3 thick. The empty rack is 53 high. With the reference drives installed it is 118.3 high before plugs and cables. |

Seat each drive directly on the floor. Allow straight vertical insertion and
removal after disconnecting that drive, with all neighboring drives and the
hub in place. The greatest enclosure size sets the common bay dimensions.
Thinner drives have more play and can lean. A snug fit or a fixed air gap for
every smaller enclosure is outside the fit claim.

## Interchangeable hub clips

The user requested upward-facing USB ports and clips. Rotate the hub a
quarter turn about its long axis so all four drive cables plug in from above.
Keep the captive host lead and opposite USB-C power input accessible from
the ends. The [hub layout reference](https://manuals.plus/asin/B0CPSSD43L.pdf)
describes port orientation. Exact port offsets, plug sizes and corner radii
are unmeasured. Use the following editable CAD choices in mm. Heights in
this section are measured from the top of the base.

- Form a transverse rail on top of the base near its front edge, within
  Y = 0 to 10. Keep both rail ends accessible. Slide the left and right
  clips onto the rail individually from their respective ends. Each clip
  includes its own captured sliding foot, releasable position lock, flexible
  arm, hook and low end stop. Use positive engagement to resist lifting and
  sliding when fitting or removing the hub. Releasing the hub must leave
  both clips locked to the rail. With the hub out, unlock either clip by
  hand and slide it off independently, including with the rack on the bridge.
- The shared wall supports the rear of the hub and joins all five guides
  throughout their common height. For the Acer, place the 5 wide arms at
  X = 4.75 to 9.75 and X = 102.75 to 107.75, measured from the left
  edge. Leave the central 93 clear above
  the hub. The hub seats directly on the base without tape or fasteners.
- Space the inside faces of the Acer arms 9.6 from the wall, giving 0.3
  clearance per face when centered. Use 2 thick front arms
  with each hook underside at 30.5, giving 0.5 vertical play. Project each
  hook 1.6 inward for 1.3 nominal overlap. Above the catch use a 0.8 high
  nose and a 45° lead-in over the 1.6 projection. Round the arm roots on
  the outside, keeping the seating area clear. Keep the sliding foot clear
  of the hub underside and allow the arms to flex above the foot.
- Use two low end stops, each 2 thick × 9 deep × 4 high, spaced 106
  inside to inside to give 0.5 clearance per end. Keep the end faces above
  the stops open for the host cable and power plug.
- Press the hub down between the clips and wall until both hooks engage.
  For removal, unplug the hub, flex the two front arms toward the front of
  the rack and lift the hub out. Allow finger access with the drives seated.
  The arms must be able to return to rest after engagement.

### Adapting to other hubs

Provide matching lock positions for each clip at 0, 5 and 10 inward from
the Acer position. Moving both clips equally gives centered hub lengths of
105, 95 and 85 with 1 total end play. Keep the same rail and locking
interface on every clip pair. Make the arm offset, hook height and end stop
geometry editable for other cross sections and connector locations.

Prove compatibility in CAD with the Acer pair at all three length positions
using 9 deep × 30 high bodies, then substitute a second pair for a synthetic
85 long × 8 deep × 32 high hub at the innermost positions. Use the same
0.3 clearance per face, 0.5 vertical play and 1.3 nominal hook overlap
for this example. This puts its centerline at Y = 17.5 and hook undersides
at 32.5 above the floor. Keep the port face accessible across the central 73.
Use this synthetic envelope solely for the design check. Supply the
Acer clips as the default and document how to generate the alternate pair
independently. Other hubs require checks of the available seat, shared wall,
hook locations, plug approaches and end clearances.

## Detachable bridge

Use two open side frames with shelf feet and two removable top crossbars,
one at the front and one at the rear. The stationary rack works with or
without this four-piece accessory. Use hand-releasable printed joints
throughout. The owner needs no screws, adhesive or modifications to the drives.

| Feature | Chosen dimensions and behavior |
| --- | --- |
| Shelf footprint | Center the bridge and lower pair under the rack in X and Y. Overall bridge width 138.5 with two 10 wide frames, leaving 118.5 clear inside. Each foot is 160 long and 6 high. |
| Lower-drive placement | Allow 6 between the 41.9 wide enclosures. The pair spans 89.8 and leaves 14.35 to each side frame when centered. The 178.75 deep drives project 9.375 beyond each end of the feet. Keep the rear cable paths open. |
| Air gap | Keep the entire footprint of both lower drives clear up to 155 above the shelf. This gives 30 above the 125 high vented tops to the lowest overhead structure. Maintain air paths out of the front, back and sides. |
| Support plane | Crossbars 10 high and 14 deep bear under the front and rear edges of the rack. Their top faces support the flat rack underside at 165 above the shelf. Leave the span between them open. |
| Installed envelope | With both desktop drives in place, allow 138.5 wide × 178.75 deep × 283.3 high (165 + 118.3) before leads, plug bodies and hand access. The 165 dimension is the seating height. Retaining tabs may extend above this plane within the rack's installed envelope. |

1. Seat the crossbars on the side frames with keyed joints, load-bearing
   shoulders and positive locks against separation and sideways racking.
   The assembly must stand independently with either or both lower drives
   absent. Keep crossbars and locks clear of the lower-drive opening.
2. Lower the empty rack onto the crossbars. Locate the base in both horizontal
   directions and clip it down with accessible side catches on the bridge.
   Capture the exposed side edges between the HDD guides. Keep all bridge
   attachments away from the hub rail, drive openings and cable approaches.
   Preserve the uninterrupted flat underside for standalone use.
3. Release the catches by hand and lift the empty rack straight off. Leave
   the bridge standing and the hub clips installed. Each lower drive must
   slide out toward the front once disconnected, independently of the other
   drive and with the upper rack installed. Allow disassembly of the unloaded
   bridge for storage.

The 30 air gap is a geometric target. Cooling performance, shelf fit, rated
load, electrical power distribution and carrying a loaded assembly are outside
modeled acceptance.

## Deliverables and acceptance

- Follow the [FreeCAD procedure](../docs/agents/freecad-validation.md) and
  [repository rules](../AGENTS.md). Provide authoritative Python source with
  centralized dimensions and one editable native FreeCAD assembly. Use seven
  physical PartDesign bodies in the default configuration (main rack with
  rail, left and right hub clips, two side frames and two crossbars).
  Use constrained sketches and named features. Supply print-oriented STLs for
  each distinct part with quantities and support STEP export. Keep hardware
  envelopes out of printable exports and generated outputs and provenance
  out of Git.
- Verify one connected valid solid per component, recompute, save and reopen,
  repeatable geometry and matching exports. Rebuild the alternate clip pair,
  verify its intended differences and confirm the same rack and bridge fit.
- Check the dimensions above against the model. Seat four reference envelopes
  together and check each vertical removal path for interference. Verify the
  shared wall meets all five guides above the base and preserves 81.6 clear
  depth in each bay. Check the hub seats against the same wall within the
  available play between the clips and stops. Inspect both hook overlaps
  through the available play and the insertion and release paths, including
  at least 1.6 outward travel per arm with the hub against the clip arms.
  Verify all specified clip positions, end stops, lock engagement, sliding
  and release paths, both on the bridge and on the shelf. Check access from
  above across the central opening (hub length minus 12) and from both ends
  above the stops. Check the approach of plug housings with drives seated,
  accounting for the distance from the hub centerline to the front HDD
  guides (7.8 for the Acer and 7.3 for the alternate profile).
  Report plug clearance assumptions and check clip root
  geometry, deflection, print layer direction and hook overhangs. Confirm
  physical fit, snap force and repeated release only from hardware evidence.
- Check the standalone and raised configurations, joint seating, positive
  retention, assembly and removal paths, upper and lower device clearances,
  30 minimum overhead gap and shelf contact. Check the support polygon with
  the rack empty, fully occupied and loaded on one side. State mass assumptions
  and limitations. Exclude lower-drive weight from bridge stability calculations.
- Print the main rack flat base down with one continuous bed contact. Orient
  each removable part independently on a broad stable face. Assess every
  first-layer island, its area, narrow sections, growth and stability until
  joined. Keep the parts compatible with single-material printing and AMS 2 Pro.
  Check each print pose and plate against the P2S 256 × 256 × 256 mm limit,
  including known manufacturing additions and profile exclusions. The 283.3
  loaded height applies only after assembly. Report CAD, GUI, slicer and
  physical evidence separately.
- Document build and validation commands, dimension origins, mounting and
  cable access, print orientations and evidence limits in the project README.
  Include the print list, bridge assembly and release order, shelf clearances,
  clip adjustment and replacement, material guidance for flexible arms,
  checking the outer plugs and access to auxiliary USB-C power. Link the
  project from the root README with the two usage configurations. Simultaneous
  operation of four bus-powered drives requires separate hardware verification.
