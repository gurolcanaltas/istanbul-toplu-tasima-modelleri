import sys
from PIL import Image, ImageChops, ImageFilter
D = sys.argv[1]
PX = {'side': 13.0 / 2000, 'front': 4.0 / 800, 'top': 13.0 / 2000}
def mask(p):
    m = Image.open(p).convert('RGBA').getchannel('A').point(lambda v: 255 if v > 128 else 0)
    # open with a 3 px window: removes the two whip antennas (8 mm), absent from LOD1/2 by design
    return m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
for lod in ('Bus_LOD1', 'Bus_LOD2'):
    for v in ('side', 'front', 'top'):
        a = mask(D + 'Bus_LOD0_' + v + '.png'); b = mask(D + lod + '_' + v + '.png')
        x = ImageChops.difference(a, b)
        total = sum(1 for p in x.get_flattened_data() if p)
        thick = 1
        # thickest band of disagreement: largest odd square window that still leaves pixels
        for k in (3, 5, 7, 9, 11, 15, 21):
            e = x.filter(ImageFilter.MinFilter(k))
            if e.getbbox() is None: break
            thick = k; bb = e.getbbox()
        print(lod, v, 'xor px', total, 'thickest band ~%.1f cm' % (thick * PX[v] * 100), (bb if thick > 1 else None))
