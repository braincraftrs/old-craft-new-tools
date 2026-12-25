import json, sys
sys.path[:0] = ["ch27","ch26","ch09","code/ch27","code/ch26","code/ch09"]
from store import connect, save
from story import story
from pack import pack, unpack
from airtime import airtime_ms
db=connect(":memory:"); now=1_810_000_000; ok=json.dumps({"t":now-10,"raw":900000,"temp":18.5})
assert save(db,"hives/north/scale",ok,now)==2
assert save(db,"hives/north/scale",ok,now)==0          # repeat dropped
for bad in ["nonsense","[]","5",'{"t":null}','{"t":5,"raw":1}','{"raw":1}','{"t":"x"}','{"t":Infinity}','{"t":%d,"new":1%s}'%(now,"0"*30)]: assert save(db,"hives/north/scale",bad,now)==0,bad
assert save(db,"wrong",ok,now)==0
assert save(db,"hives/north/scale",json.dumps({"t":now-5,"temp":999,"raw":None}),now)==0
assert save(db,"hives/north/scale",json.dumps({"t":now+9999999,"raw":4}),now)==0
r={"t":now,"raw":-1234567,"battery":3710,"temp":-4.25}; assert unpack(pack(r))==r and len(pack(r))==12
r["temp"]=None; assert unpack(pack(r))==r
assert abs(airtime_ms(25,7)-61.7)<.1, airtime_ms(25,7)   # value from public LoRaWAN calculators
assert abs(airtime_ms(25,12)-1482.8)<1, airtime_ms(25,12)
db=connect(":memory:")
for d in range(4):
    for h in range(24): save(db,"hives/north/scale",json.dumps({"t":now+d*86400+h*3600,"raw":900000+d*20000+(120000 if d>=2 else 0)}),now+9e6)
for l in story(db,[{"hive":"north","day":"2027-05-13","action":"added a box"}],"north",1/21000,0): print(l)
print("store OK")
