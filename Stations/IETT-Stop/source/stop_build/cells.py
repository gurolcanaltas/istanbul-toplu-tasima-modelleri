# Atlas cell table (pixels, origin top-left, x right, y down). Shared by atlas.py and the mesh builders.
ATLAS = 1024
CELL = {
    'POSTER':      (4, 4, 304, 548),      # CLP artwork, generic non-brand
    'GLASS_IBB':   (312, 4, 568, 516),    # rear glass panel, etched emblem + stripes + url (alpha in atlas)
    'GLASS_IETT':  (576, 4, 832, 516),
    'GLASS_PLAIN': (840, 4, 904, 516),    # rear glass panel, stripes only
    'INFO':        (912, 4, 1020, 374),   # backlit information panel
    'SIGN':        (912, 382, 1020, 490), # top sign
    'BENCH':       (312, 524, 1016, 640), # seat plate plan view with perforation
    'KERB':        (4, 556, 304, 588),    # yellow / white kerb band
    'BLACK':       (4, 596, 40, 620),
    'GREY':        (44, 596, 80, 620),
    'WHITE':       (84, 596, 120, 620),
    'NAVY':        (124, 596, 160, 620),
    'RUBBER':      (164, 596, 200, 620),
    'STEEL_L1':    (204, 596, 300, 620),  # LOD1 flat steel tone, non-metal material, reads like LOD0 steel at distance
    'STEEL':       (4, 628, 260, 1020),   # brushed, grain along +v
    'PAVE':        (268, 648, 780, 840),  # platform tiles
    'CONC':        (268, 848, 524, 900),  # concrete side
    'DUST':        (532, 848, 788, 1020), # dusty polycarbonate, alpha 0.55
    'STEEL2':      (796, 648, 1020, 1020),# column sheet, grain along +v, grime at the foot
}
def cell_uv(name, u, v):
    """u, v in 0..1 inside the cell (v up) to atlas uv."""
    x0, y0, x1, y1 = CELL[name]
    return ((x0 + (x1 - x0) * u) / ATLAS, 1.0 - (y1 - (y1 - y0) * v) / ATLAS)
