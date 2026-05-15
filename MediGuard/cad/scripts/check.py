import sys; sys.argv=["build.py","out"]
exec(open("build.py").read())
statics = dict(static)
for i,b in enumerate(drive):
    if b.is_watertight and b.volume>50: statics[f"drive{i}"]=to_mf(b)
ground = box(-500,500,-500,500,-200,GROUND)
def vol(a,b): return (a ^ b).volume()
print("== gear mesh / jaw self-collision")
for a in [-4,0,10,20,30,40]:
    A,B = jaw_pose(a)
    print(f" alpha {a:>3}: jawA^jawB {vol(A,B):.2f} mm3, jawA^ball {vol(A,ball_local):.1f}, jawA^frame {vol(A,gripper_frame):.2f}, jawA^servo {vol(A,servo):.2f}")
print("== sweep")
worst={}
for th in list(np.arange(THETA_GRAB, 86, 2.5)):
    am, tip = arm_pose(th)
    g = gripper_at(th, 0.0)
    issues=[]
    for gk, gm in g.items():
        if gk in ("capR","capL","tube","sleeveR","sleeveL"): continue
        v = vol(gm, am)
        if v>0.5: issues.append(f"{gk}x arm {v:.0f}")
        for sk, sm in statics.items():
            v = vol(gm, sm)
            if v>0.5: issues.append(f"{gk}x{sk} {v:.0f}")
        if gk!="ball" and vol(gm, ground)>0.5: issues.append(f"{gk}x ground")
    # min gap gripper body (frame+servo+jaws) to arm
    body = g["frame"]+g["servo"]+g["jawA"]+g["jawB"]
    gap_arm = body.min_gap(am - (am ^ box(-500,500,tip[0]-25,tip[0]+25,tip[1]-25,tip[1]+25)) , 60)
    gap_st = min(body.min_gap(sm, 60) for sm in statics.values())
    print(f" theta {th:6.1f}: hinge Y{tip[0]:7.1f} Z{tip[1]:6.1f} | gap to arm {gap_arm:5.1f} | gap to robot {gap_st:5.1f} | {issues if issues else 'OK'}")
