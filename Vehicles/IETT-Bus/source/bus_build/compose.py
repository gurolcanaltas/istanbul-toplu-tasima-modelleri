import sys
from PIL import Image, ImageFilter
D, ATLAS = sys.argv[1], sys.argv[2]
ELEV = {'RIGHT': (0, 0, 1024, 282), 'LEFT': (0, 282, 1024, 564), 'FRONT': (0, 564, 220, 846), 'REAR': (220, 564, 440, 846), 'TOP': (440, 564, 1024, 689)}
base = Image.open(ATLAS).convert('RGB')
for n, (a, b, c, d) in ELEV.items():
    im = Image.open(D + 'elev/' + n + '.png').convert('RGBA')
    assert im.size == (c - a, d - b), im.size
    mask = im.getchannel('A').point(lambda v: 255 if v > 128 else 0)
    rgb = Image.new('RGB', im.size, (0, 0, 0)); rgb.paste(im.convert('RGB'), (0, 0), mask)
    for _ in range(12):
        grown = rgb.filter(ImageFilter.MaxFilter(3))
        m2 = mask.filter(ImageFilter.MaxFilter(3))
        rgb = Image.composite(rgb, grown, mask)
        mask = m2
    base.paste(rgb, (a, b))
base.save(ATLAS)
print('atlas composed', base.size)
