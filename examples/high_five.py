"""Smallest example: two people high five, then one spins with stiff pigtails. Needs the RobloxShorts cast.
blender -b --factory-startup -P high_five.py"""
import sys
sys.path.insert(0, r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts"); import motion as M, interact as I, hair
sys.path.insert(0, r"C:\Users\ASUS\RobloxShorts\story_string\anim"); import lib, knees
C = lib.load(("Boom", "Wren")); lib.tidy()
boom, wren = knees.add(C["Boom"]), C["Wren"]; knees.ankles(wren)

def high_five(distance):
    boom.reset(); boom.place((-distance / 2, 0, 0), 66); boom.rot("chest", 0, 0, 20)      # turned to the camera, right shoulder forward
    wren.reset(); wren.place((distance / 2, 0, 0), -66); wren.rot("chest", 0, 0, 20); I.upd()
    return max(I.meet(boom, "R", wren, "R", (0, -.20, 1.10), (1, 0, 0)))      # how far the worst hand missed, in metres

distance = I.fit(high_five, .5, 1.6)                          # the furthest they can stand and still really touch
print("stand", round(distance, 2), "m apart, missed by", round(high_five(distance), 4), "m, visible gap", round(I.seen_gap(boom, "R", wren, "R"), 4), "m")
wren.reset(); wren.place((0, 0, 0), 0); I.upd()
tails = hair.Tails(wren, [["Wren_twin-1"], ["Wren_twin1"]])
for f in range(24):
    wren.place((0, 0, 0), 15 * f); I.upd()                    # she spins once
    tails.apply()                                             # stiff: it turns with her and goes through nothing
print("hair followed for 24 frames")
