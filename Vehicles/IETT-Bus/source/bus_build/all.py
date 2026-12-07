exec(open(D+"atlas.py").read()) if not __import__('os').path.exists(D+'.atlas_ok') else None
for f in ("body.py","fit.py","interior.py","exterior.py","louver.py","wheels.py","w2.py"):
    exec(open(D+f).read())
exec(open(LIB).read())
atlas_mat('Bus_Paint', rough=.28); atlas_mat('Led', rough=.35, emission=True, strength=3.5)
exec(open(D+"decals2.py").read())
exec(open(D+"convert.py").read())
