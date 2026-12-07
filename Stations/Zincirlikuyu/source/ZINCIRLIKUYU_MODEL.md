# Zincirlikuyu station model

Source `ZincirlikuyuStation.blend`. Builders `zincirlikuyu_build/`, run order (z_map.py, which fetched Mapbox tiles, is not included): `z_net`, `z_atlas`, `z_build` (Blender), `z_preview` (Blender, preview only), `z_export` (Blender), `z_optimize`, `z_verify`, `z_compare`.

## Travel direction
Three independent sources agree. Map one-way arrows (streets-v8 z16), İETT directional routes in `corridor.json`, and successive video frames (metrobus-central, t = 11, 13, 15, 17 s: a bus walks clockwise round the S ring).

All four rings run clockwise, north up. The buses change level: the rings connect the low level (D100 grade) to the deck beside Büyükdere.

| Direction | Enters | Goes round | Leaves |
|---|---|---|---|
| From the west (34G east) | corridor bridge, then SSW on the west deck | W ring clockwise, descending; platform_west on its exit | low level ESE under Büyükdere, then SE lane |
| From the SE (34G west) | SE lane, mapped tunnel | E ring inner lane clockwise; platform_east; low level WNW under Büyükdere; N ring clockwise, climbing | SSW on the west deck, then west on the corridor bridge |
| Turnback from the west (34BZ, 34) | as first row, to platform_west | S ring clockwise, climbing; NNE on the east deck; E ring outer lane, then inner lane to platform_east; N ring | as second row |
| Turnback from the SE (34Z, 34U) | as second row, to platform_east | N ring, whole west deck, W ring, platform_west | SE lane |

### Where the current app disagrees
| Current (`ZincirlikuyuInterchange.swift`) | Map and references |
|---|---|
| One semicircle, radius 37, centre about (14, -92) in L | Four rings, centreline radius about 18 (N, S), 30 (W), 30-40 (E) |
| Runs counter-clockwise (SW, SE, NE of its centre) | Clockwise |
| Bus lanes stay on one corridor, ±lane offset | The two directions are 40-100 m apart inside the station |
| Buses at grade under a "D100 deck" 100 x 96 m | D100 and low bus legs below; the deck carries Büyükdere and two bus decks |
| One island platform on the corridor | Two separate platforms: on the W ring exit and on the E inner ring |
| Corridor centreline (`corridor.json`) has a false kink around (-92, 22) to (-140, 10) | Mean of two directions that diverge; not a road |

## Frame and conversion
Station local frame L = Blender frame: X east, Y north, Z up, metres. Origin O is stop 900081 as in `corridor.json` (41.066210588, 29.013606645), Z = 0 at D100 level.

App frame is `GeoFrame` with origin 41.0674, 28.98 (`TransitData.swift:85`): scene x east, z south.

```
scene.x = 2813.7489 + X
scene.z =  132.0849 - Y
scene.y = baseHeight + Z
```
Metres per map point 0.11228527 measured from MapKit (`z_frame_check.swift`), so scene metres are 0.24 % under true metres. The mesh needs a node at `(2813.7489, baseHeight, 132.0849)`, no rotation, OBJ axes x, y = Z, z = -Y. Deck level is Z = 7.0.

Registration of the video frame `skyscrapers-04`: 0.319 m/px, frame up = azimuth 21.8°, O at pixel (762, 198). Plot: `renders_zincirlikuyu/map_on_frame.png`.

## Files (`export/app/`, not in Resources)
| File | Tris | Materials | Size |
|---|---|---|---|
| `zincirlikuyu_lod0.iettmesh` | 15,205 (limit 60k) | 8 | 1.27 MB |
| `zincirlikuyu_lod1.iettmesh` | 3,564 (limit 8k) | 3 | 0.29 MB |
| `zincirlikuyu_atlas.png` | 1024 x 1024 palette and sign band, no reference pixels | | |

Node: one mesh per LOD, `zincirlikuyu_station`; build both and swap by distance. In Blender: collections `ZK_LOD0`, `ZK_LOD1`; `ZK_Preview` (ground, map stand-ins, buses, cameras) is never exported.

| Material | LOD | Binding |
|---|---|---|
| ZK_Asphalt | 0, 1 | İETT asphalt (`asphalt_03_2k`), alpha 0.82, UV is metres / 2.05, wrap repeat |
| ZK_LaneMark | 0 | atlas, separate from the surface |
| ZK_Concrete | 0, 1 | atlas; in LOD1 holds everything opaque |
| ZK_Steel, ZK_Green | 0 | atlas |
| ZK_Lamp | 0 | atlas with emission, for night (`setNight`); no separate lamp element in LOD1 |
| ZK_Sign | 0 | atlas, generic ZİNCİRLİKUYU only |
| ZK_Glass | 0, 1 | flat, alpha 0.28, tint A8C8CA (as the tram shelter glass; the earlier near-black tint read as opaque at night), double sided; all roofs, no opaque glazing |

Asphalt must keep `writesToDepthBuffer = true`: triangles are ordered top surface first with 1.2 cm steps, so overlaps at junctions fail the depth test and do not darken twice.

## Bus path: `export/zincirlikuyu_bus_path.json`
`frame`, `bus`, and `paths[]`. Each path: `id`, `description`, `length_m`, `min_radius_m`, `max_grade`, `stops[]` (`name`, `s`, `point`, `tangent`, `doors`), `entry`, `exit`, `s[]`, `points[]`. Points are `[scene x, height above baseHeight, scene z]` at 1.5 m. Bus travels in point order; platforms are on the right of travel, matching the +x doors of the model.

| Path | Length | Min radius | Against arrows | Max offset from map | Stops at s |
|---|---|---|---|---|---|
| through_east | 964 m | 17.9 m | 0 of 228 | 2.2 m | 470.5 |
| through_west | 1155 m | 14.2 m | 0 of 292 | 2.1 m | 574.3 |
| turnback_from_west | 1510 m | 14.2 m | 0 of 316 | 4.9 m | 470.5, 928.1 |
| turnback_from_east | 1540 m | 14.2 m | 0 of 514 | 2.1 m | 574.3, 1046.3 |

The 2 m is the ±2.05 m lane on the two-way bridge; the 4.9 m is the deliberate shift from outer to inner lane before platform_east. Road mesh centrelines stay within 0.86 m of the map line. Max turn per sample 6.8°, no tangent jump. Max grade 10.4 % on the N ring. Run `z_verify.py` to reproduce.

## Replacing `ZincirlikuyuInterchange`
Another agent owns the Swift code; nothing there was changed.
1. Copy `zincirlikuyu_lod*.iettmesh` and the atlas to Resources, add to the target, load with `IETTMeshFile.load`. Add the names to a mesh list.
2. Replace `make(night:)` at `WorldBuilder:211` with the node above. Bind ZK_Asphalt as in the İETT road and set `transparency` on ZK_Glass.
3. `route` becomes a `RouteGeometry` of the chosen path; `pose`, `elevation`, `pitch` read it. Height comes from `points[i][1]`, not the current `elevation(at:)`.
4. Keep `canopyType=open` at `WorldBuilder:127` or skip `StationModel.make` for 900081: the old canopy sits at O, on top of Büyükdere.
5. Rewrite the turn logic at `TransitStore:458-469, 515-517` to enter at the path start and hold at each `stops[].s`. Reserved loop stays one bus at a time only if wanted; the paths share only the N ring, deck and W ring sections.
6. `terrainCeiling` must follow the path within 240 m: the rings rise to 7 m, the tunnel falls to -5.5 m. `accessRuns`, `pierCenters` are gone.
7. Articulation: path radius 14.2 m gives about 0.46 rad (estimated from the axle positions, not simulated), inside the ±0.6 rad clamp.

## Known mismatches
- Path ends do not meet the app lanes exactly. West end: 1-5 m. SE end: exit 15.5 m from the İETT eastbound route and 29 m from the corridor centre, entry 25.7 m and 12.3 m. Blend the last 60 m to `lanePose`; the map and the İETT trace differ there.
- The mapped tunnel (y to -5.5) lies below the map ground. Without a hole in the terrain the bus and road there are hidden; the portals stand above ground. Not tested in Mapbox.
- Deck height 7.0 m and level split are read from `structure`, `layer` and photos, not surveyed. The Büyükdere ramps (55 m, 12.7 %) are invented so the deck meets flat map ground.
- Platforms are offset curves of the bus lane, roughly 5 m from the OSM platform lines (estimated, not measured), so buses stand beside them. platform_west runs under the deck for most of its length; canopy only on the open part.
- OSM footbridges were read as the covered walkways beside Büyükdere; the 5 m difference to the frame was settled for the frame. Purpose of the dark roofs is an inference.
- Service buildings, plazas, hatch plates are hand-placed from one frame, ±2 m. Hatch outlines are straight, reference has curved yellow edges. Stairs are generic, underpasses are not modelled.
- Budget has room: 15k of 60k. Trees are low-poly and look coarse at street level.
- Not run in the app. No device check.
