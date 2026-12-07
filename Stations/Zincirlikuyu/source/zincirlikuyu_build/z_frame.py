"""App frame: GeoFrame (RouteGeometry.swift) with origin TransitData.swift:85. Scene x east, z south.
Station local frame L: origin O = stop 900081 (corridor.json), X east, Y north, Z up, metres. Blender uses L directly.
scene.x = O_SCENE_X + X, scene.z = O_SCENE_Z - Y, scene.y = baseHeight + Z.  Stdlib only; imported inside Blender too."""
import math
APP_LAT, APP_LON = 41.0674, 28.98
O_LAT, O_LON = 41.066210588, 29.013606645
WORLD = 2.0 ** 28
def _mp(lon, lat):
    s = math.sin(math.radians(lat))
    return ((lon + 180.0) / 360.0 * WORLD, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * WORLD)
MPP = 0.11228527325454642  # MKMetersPerMapPointAtLatitude(41.0674), measured by z_frame_check.swift; 0.24 % under true metres
_o = _mp(APP_LON, APP_LAT)
def scene(lon, lat):
    p = _mp(lon, lat)
    return ((p[0] - _o[0]) * MPP, (p[1] - _o[1]) * MPP)
O_SCENE_X, O_SCENE_Z = scene(O_LON, O_LAT)
def local(lon, lat):
    x, z = scene(lon, lat)
    return (x - O_SCENE_X, O_SCENE_Z - z)
def local_to_scene(X, Y): return (O_SCENE_X + X, O_SCENE_Z - Y)
# Video frame registration: skyscrapers-04 (960x540), metres per px, azimuth of frame up, pixel of O.
F_S, F_AZ, F_OX, F_OY = 0.319, 21.8, 762.0, 198.0
def frame_to_local(px, py, k=1.0):
    "Pixel in the 960x540 frame (k=2 for the doubled overlay) to L."
    a = math.radians(F_AZ); dx = (px / k - F_OX) * F_S; dd = (py / k - F_OY) * F_S
    return (dx * math.cos(a) - dd * math.sin(a), -dx * math.sin(a) - dd * math.cos(a))
def local_to_frame(X, Y, k=1.0):
    a = math.radians(F_AZ); u = X * math.cos(a) - Y * math.sin(a); v = -(X * math.sin(a) + Y * math.cos(a))
    return ((F_OX + u / F_S) * k, (F_OY + v / F_S) * k)
if __name__ == '__main__':
    print('MPP', MPP, 'O scene', O_SCENE_X, O_SCENE_Z)
