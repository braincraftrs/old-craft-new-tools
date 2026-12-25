import random, sys
sys.path[:0] = ["ch25", "code/ch25"]
from gate import Gate
def feed(g, seq):
    for a, b in seq: g.update(a, b)
IN=[(1,0),(1,1),(0,1),(0,0)]; OUT=[(0,1),(1,1),(1,0),(0,0)]
g=Gate(); feed(g,IN+OUT+OUT+[(1,0),(0,0)]+[(1,0),(1,1),(1,0),(1,1),(0,1),(0,0)]+[(1,0),(1,1),(1,0),(0,0)])
got=g.take(); assert got==(2,2,2),got; assert g.take()==(0,0,0)
# random day: true passages, turn-backs, dithering
r=random.Random(2); g=Gate(); ti=to=tb=0
for _ in range(5000):
    k=r.random()
    if k<.45: s=IN; ti+=1
    elif k<.9: s=OUT; to+=1
    else: s=[(1,0),(0,0)] if r.random()<.5 else [(0,1),(1,1),(0,1),(0,0)]; tb+=1
    if len(s)==4 and k<.9 and r.random()<.3: s=s[:2]+[s[0]]+s[1:]
    feed(g,s)
assert g.take()==(ti,to,tb)
print("gate OK", ti, to, tb)
