import sys
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; counts = sys.argv[2:5]
names = ['LOD0', 'LOD1', 'LOD2']
W_, H_ = 640, 360
out = Image.new('RGB', (W_ * 3, H_ * 2), (230, 230, 230))
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 24)
except Exception:
    font = ImageFont.load_default()
for j, v in enumerate('AB'):
    for i, n in enumerate(names):
        im = Image.open('%s/_cmp_Bus_%s_%s.png' % (R, n, v)).convert('RGB').resize((W_, H_), Image.LANCZOS)
        out.paste(im, (i * W_, j * H_))
        d = ImageDraw.Draw(out)
        if j == 0:
            d.text((i * W_ + 14, 12), n + ' ' + counts[i], fill=(25, 25, 25), font=font)
out.save(R + '/bus_lods.png')
print('saved')
