import random, sys
sys.path[:0]=["ch29","code/ch29"]
from cabinet import Cabinet
from tilt import Guard, angle
def run(c, hours, power=1.0, broken_at=None, stuck=False, leak=1.0):
    air=18.0; honey=18.0; r=random.Random(1); hi=0; log=[]
    for t in range(int(hours*3600)):
        on=c.step(t, None if broken_at and t>broken_at else air+r.gauss(0,.05))
        if stuck: on=True
        air+= (on*power*0.02) - (air-18)*0.00025*leak - (air-honey)*0.0004; honey+=(air-honey)*0.00006; hi=max(hi,air); log.append((t,air,honey,on))
    return hi,log
c=Cabinet(); hi,log=run(c,11); assert c.fault is None and hi<39.5,(c.fault,hi); late=[a for t,a,h,o in log if t>4*3600]; assert 37<min(late) and max(late)<39.2,(min(late),max(late))
print("normal: max %.1f, honey after 11 h %.1f"%(hi,log[-1][2]))
c=Cabinet(); run(c,3,broken_at=1200); assert c.fault=="sensor lost"
c=Cabinet(); run(c,3,power=0); assert c.fault=="heats but doesn't get warmer"
c=Cabinet(); hi,_=run(c,3,stuck=True); assert c.fault=="too hot"; print("stuck relay reaches %.0f: software can't stop it"%hi)
c=Cabinet(); run(c,13); assert c.fault=="finished"
g=Guard((0,0,1)); assert [g.check(x) for x in [(0,0,1)]*3+[(.4,0,.9)]*5]==[0,0,0,0,0,1,0,0]
g=Guard((0,0,1)); assert not any(g.check((.5,0,.8),True) for _ in range(9)); assert not any(Guard((0,0,1)).check((.1,.05,1)) for _ in range(9))
assert round(angle((0,0,1),(1,0,0)))==90
print("devices OK")
