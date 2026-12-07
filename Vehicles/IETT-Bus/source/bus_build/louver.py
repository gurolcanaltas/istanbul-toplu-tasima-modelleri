exec(open(LIB).read())
# Engine louvres on the left rear black band: real slats in a framed recess + side intake
b = Builder()
y0, y1, z0, z1 = -5.56, -4.62, 1.72, 2.58
sx = -1
n = 18
def X(z, ins): return sx * (hw(z) - ins)
# frame
seal_side(b, y0, y1, z0, z1, .02, sx, m='Rubber', w_out=.012, w_in=.006, lip=.005, deep=.02)
# dark back
v = [(X(z0, .05), y0 + .01, z0 + .01), (X(z0, .05), y1 - .01, z0 + .01), (X(z1, .05), y1 - .01, z1 - .01), (X(z1, .05), y0 + .01, z1 - .01)]
b.add(v, [(3, 2, 1, 0)], 'Bus_Cut')
for i in range(n):
    z = z0 + (z1 - z0) * (i + .5) / n
    v = [(X(z, .006), y0 + .005, z + .012), (X(z, .006), y1 - .005, z + .012), (X(z, .040), y1 - .005, z - .016), (X(z, .040), y0 + .005, z - .016)]
    b.add(v, [(3, 2, 1, 0)], 'Frame_Black')
# small vent above louvers (as the reference shows) on the same side
o = b.build('Bus_Engine_Louvres', 'Bus_Body')
print(tris(o))
