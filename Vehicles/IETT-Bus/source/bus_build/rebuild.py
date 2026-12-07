# Full rebuild in order (keeps wheels unless asked)
for f in ("body.py","fit.py","interior.py","exterior.py","louver.py","decals.py"):
    exec(open(D+f).read())
