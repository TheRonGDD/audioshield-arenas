from creatures import *
m = Mesh()
for k, (f, s) in enumerate(((silver, 1), (lantern, 1.6), (deep, .7))): m.append(f, basis((1, 0, .25)), (0, .28 - .25 * k, 0), s)
m.save("pv_fish"); m = Mesh(); m.append(crab); m.save("pv_crab"); m = Mesh(); m.append(j); m.save("pv_jelly")
