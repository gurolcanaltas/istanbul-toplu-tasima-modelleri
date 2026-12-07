#!/usr/bin/env python3
"Side by side: model top-down and a video frame, same crop. python3 -I z_compare.py <W> (working check, the watermarked frame stays in renders_zincirlikuyu)."
import sys, os
from PIL import Image
W = sys.argv[1]; a = Image.open(W + '/renders_zincirlikuyu/top_down.png').convert('RGB'); b = Image.open(W + '/references_zincirlikuyu/zincirlikuyu-skyscrapers-d-04.jpg').convert('RGB').resize(a.size)
S = Image.new('RGB', (a.width, a.height * 2 + 6), 'white'); S.paste(a, (0, 0)); S.paste(b, (0, a.height + 6)); S.save(W + '/renders_zincirlikuyu/compare_top_vs_frame.png')
