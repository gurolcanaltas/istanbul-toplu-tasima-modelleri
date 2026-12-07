# Inner duals only: lighter tyres (seen from rear/below only)
exec(open(LIB).read())
SIDEPROF = [(.30, .112), (.40, .135), (.495, .122), (.53, .09), (.53, -.09), (.495, -.122), (.40, -.135), (.30, -.112)]
for nm, sign in (('Wheel_RR_Inner', 1), ('Wheel_RL_Inner', -1)):
    v, f = [], []
    seg = 20; n = len(SIDEPROF)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, x in SIDEPROF:
            v.append((sign * x, r * math.cos(a), r * math.sin(a)))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(n - 1):
            q = (s * n + i, s * n + i + 1, t * n + i + 1, t * n + i)
            f.append(q if sign > 0 else q[::-1])
    o = new_obj(nm, v, f, 'Rubber', 'Bus_Wheels', smooth=40)
    o.location = (sign * (1.10 - .30), AXLE_R, ROLL_R)
print('ok')
