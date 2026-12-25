"""Simulated hive data behind the Chapter 23 charts. Checks drift.py and events.py."""
import math,os,random,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","ch23"))
K=0.012
def season():
    r=random.Random(4); t=[];true=[];temp=[];w=36.0; wet=0
    ev=[]
    N=120*96; add=0
    for i in range(N):
        d=i/96; day=int(d); h=(d-day)*24
        flow = 0.3 if day<18 else 2.3 if day<32 else 0.1 if day<62 else 1.0 if day<82 else -0.15
        rr=random.Random(day*7+1); flow*=rr.uniform(.45,1.4) if flow>0 else 1
        rain = day in (12,13,41,55,70,95)
        if rain: flow=-0.25
        # gain in daylight 9-19, evaporation at night (30% of intake)
        g=flow*1.35/40 if 9<=h<19 and flow>0 else (flow-1.35*flow)/56 if flow>0 else flow/96
        add+=g
        if i==26*96+44: add+=6.0; ev.append((i,'Boxes added',6.0,1))
        if i==44*96+50: add-=1.9; ev.append((i,'Swarm leaves',-1.9,0))
        if i==86*96+40: add-=21; ev.append((i,'Honey taken off',-21,1))
        if rain and 6<=h<7.25: wet+=.25
        wet*=0.985 if not (rain and h<14) else 1
        dip=0
        if flow>-.2 and not rain and 7.5<h<20:
            dip=.24*(1-math.exp(-(h-7.5)*1.6)) if h<18 else .24*max(0,(20-h)/2)
        T=9+9*math.sin(math.pi*min(d,100)/130)+6.5*math.sin((h-9)/24*2*math.pi)*(0.4 if rain else 1)+rr.uniform(-2.5,2.5)*.6
        t.append(d);temp.append(T);true.append(w+add+wet-dip)
    raw=[a+K*(b-20)+r.gauss(0,.008) for a,b in zip(true,temp)]
    return t,true,temp,raw,ev
def dummy(days=7):
    r=random.Random(9);out=[]
    for i in range(days*96):
        h=(i%96)/4;d=i/96
        T=17+2.5*math.sin(d)+7*math.sin((h-9)/24*2*math.pi)
        out.append((T,30+K*(T-20)+r.gauss(0,.008)))
    return out
if __name__=='__main__':
    from drift import learn,correct
    import events
    rows=dummy(); k=learn(rows); print('k g/C',k*1000)
    b=[w for _,w in rows]; a=[correct(w,T,k) for T,w in rows]
    print('before %.0f g after %.0f g'%((max(b)-min(b))*1000,(max(a)-min(a))*1000))
    t,true,temp,raw,ev=season()
    kg=[correct(w,T,k) for w,T in zip(raw,temp)]
    print([(round(t[i],1),round(j,2)) for i,j in events.steps(kg)]); print([(round(t[i],1),n) for i,n,_,_ in ev]); print(min(kg),max(kg))
