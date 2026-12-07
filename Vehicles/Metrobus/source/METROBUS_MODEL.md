# Articulated metrobus model

Source `IETTMetrobus.blend`, builders `metrobus_build/` (run order: m_body, m_fit, m_bellows, m_wheels, m_atlas, m_convert, m_bake, m_lods, m_export; then optimize_metrobus.py and app_build/obj_to_iettmesh.py). `IETTBus.blend` is unchanged.
Frames: Blender +Y forward, +X door side, Z up. App/OBJ: x = x, y = z_blender, z = -y_blender, forward is -z.

## Dimensions (app metres)
| | |
|---|---|
| Overall length | 18.65 m, nose z = -9.40, tail z = +9.25 |
| Body width | 2.55 m (mirrors ±1.605) |
| Height | 3.035 roof, 3.215 pods, 3.34 antenna |
| Hinge | x = 0, z = +1.67, vertical axis (same as capacity) |
| End plates | front z = 1.05, rear z = 2.30 (same as capacity) |
| Doors | 4 on +x: z -8.73..-7.46, -4.25..-2.95, +3.10..+4.35, +7.13..+8.37 |

Capacity bounds measured (`capacity_*.obj`): z -9.912..9.871 (19.78 m), x ±1.72 with mirrors, roof y 3.322. The brief's 18.5-18.7 m wins over that length: the new model is 0.51 m shorter at the nose and 0.62 m shorter at the tail. Hinge and plates match exactly.

## Nodes and files (`export/app/`, not in Resources)
| Node | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| `front` | iett_metrobus_front_lod0 | _front_lod1 | _front_lod2 (includes inner drum) |
| `rear` (position z=+1.67, child mesh z=-1.67) | iett_metrobus_rear_lod0 | _rear_lod1 | _rear_lod2 |
| `bellows` (child of root, not rotated) | iett_metrobus_bellows_lod0 | _bellows_lod1 | none |
| `wheel_{0,1,2}_{left,right}` | iett_metrobus_wheel_left_lod0, _wheel_right_lod0 | baked | baked |

Atlas: `iett_metrobus_atlas.png`, 2048 x 1280, no brands, no plate characters, LED reads METROBUS. Also in `textures/`. Staging OBJs in `export/metrobus_obj/`.

## Counts
| | Tris per bus | Materials | Draw calls |
|---|---|---|---|
| LOD0 | 41,879 (limit 45k), wheels 2,512 x 6 | 7: Aluminium, Bus_Interior, Bus_Lamps, Bus_Paint, Glass_Dark, Led, Rubber | 27 |
| LOD1 | 5,555 (limit 7k), wheels baked | 4: Bus_Paint, Glass_Opaque, Led, Rubber | 9 |
| LOD2 | 912 (limit 1.2k) | 1: Bus_Paint | 2 |

Lamps and interior are separate named elements, so `setNight` works unchanged. Glass_Dark is transparent black, the app's `transparency = 0.35` applies.

## Axles: CHANGED, integrator must update
| Wheel node | Parent | Position (x, y, z in bus frame) |
|---|---|---|
| wheel_0 | front | ±1.10, 0.53, -6.60 |
| wheel_1 | front | ±1.10, 0.53, -0.65 |
| wheel_2 | rear | ±1.10, 0.53, +5.95 (rear node local z = 5.95 - 1.67 = 4.28) |

Differences from `SceneAssets.swift`: three axles, not four (no `wheel_3`, z 5.0 and 8.05 are gone); x ±1.10, not ±1.255; y and radius 0.53, not 0.59 and 0.57. So `wheelAngle` must be `-wheelTravel/0.53`, not `/0.57`. Static inner duals (x ±0.80) on wheel_1 and wheel_2 axles are in the section meshes. Wheels spin about X, origin on axle centre.

## Bellows scheme: nested rigid drums, no skinning, no shader, no extra animation
Two pleated drums, both surfaces of revolution about the hinge axis:
- Inner drum and lower lid plus lower turntable ring: node `bellows`, fixed to the front (radius 1.185-1.222, top 2.935).
- Outer drum and upper lid plus upper ring and draw arm: inside the `rear` mesh, so it turns with `rear` (radius 1.237-1.272, top 2.985).

Because both revolve about the same axis, setting `rear.eulerAngles.y` slides one skin over the other with constant clearance (0.015 m radial, 0.020 m lids) at any angle. On the outside of a bend the inner drum is exposed; on the inside the outer drum runs through the front plate into the solid block behind it (`F_SOLID`, `R_SOLID`, no cavity there). `bellows` must not be rotated.

Measured by `m_check_articulation.py`, at ±0.6 rad: outer skin reaches y -0.622 (solid ends -0.42), inner skin -2.711 (solid ends -2.97), both at least 0.10 m inside the side walls, plate corners 0.42 m apart. Tearing or body contact: none. Safe for the ±0.35 and ±0.6 clamps at `CityMapView.swift:408`. Note `BusModel.articulate` still clamps to ±0.25.

## Plugging in
1. Copy `export/app/iett_metrobus_*` to the app's resource folder.
2. Load with `IETTMeshFile.load`, add names to a mesh list like `IETTAssetData.meshNames`.
3. Material names are the existing ones, but they must bind the metrobus atlas: use a second `IETTMaterialLibrary` whose `busAtlas` is `iett_metrobus_atlas`. Do not share the 12 m cache.
4. Build `root > front, bellows, rear` as in `BusModel.make`, rear offset as in the table. LOD2 has no `bellows`. Swap LODs like `IETTVehicleModels`.
5. Do not add `bus_rear_lights` from `BusModel.instance`: its boxes at z 8.16-8.21 sit inside this tail. Lamps are in the mesh; if a stop lens overlay is wanted, tail surface is z = +9.25.
6. Night quads in `IETTNightLights` are placed for the 12 m bus: nose z = -9.40, tail z = +9.25.

## Open points
- Not run in the app. `Bus_Paint` intensities in the library were tuned for yellow, so white may clip in sun.
- LOD0 costs 27 draw calls against the 12 m bus's 15; check the 140 budget if several appear near the camera.
- Pleats slide rather than compress: on the inside of a bend they do not bunch up. Reads fine at app distance, visible in close-up.
- Small steps where roof meets the flat end plates, visible from directly above.
- Glass in Blender renders uses alpha 0.55, the app uses its own 0.35.

Renders: `renders_metrobus/`. File check: `python3 -I metrobus_build/m_verify_files.py <W>`.
