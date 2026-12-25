import random, sys
sys.path[:0]=["ch28","code/ch28"]
from baseline import unusual, odd_one_out
from alerts import Alert, food_left, message
a=Alert("x"); seq=[1,1,0,1,1,1,1,0,0,None,0,0,0]
assert [a.check(s) for s in seq]==[None]*5+["start"]+[None]*5+["end",None]
assert unusual(1,[1,2]) is None and unusual(9,[1]*10)>3
assert odd_one_out({"a":2,"b":2.2,"c":1.9,"d":-1})==["d"] and odd_one_out({"a":1,"b":9})==[]
assert food_left(30,20,.2)==50 and food_left(1,2,-1) is None
r=random.Random(4); naive=quiet=0
al=Alert("low",3,4)
for i in range(5000):
    bad=r.gauss(0,1)>2; naive+=bad; quiet+=al.check(bad)=="start"
print("naive",naive,"quiet",quiet); print(message("north","food is low","about 9 days left","feed this week"))
print("alerts OK")
