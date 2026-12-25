# Run with: micropython test/fake_run.py   (the driver and the scale node on simulated chips)
# Like a real ESP32, the simulated board counts its seconds from the year 2000 and forgets the
# time when it loses power. The lines that begin with "hives/" are what it sent to the broker.
# test_chain.py puts them into the real table.
import sys, os, time, json
class Mod: pass
def mod(name, **k):
    m=Mod()
    for a,b in k.items(): setattr(m,a,b)
    sys.modules[name]=m; return m
class Chip:
    values=[]; reads=0; high_at=None; powered_down=False
    def __init__(s): s.n=0; s.bit=0; s.level=0
    def sck(s,v=None):
        if v==1 and s.level==0:
            s.n+=1
            if s.n==1: s.cur=Chip.values[Chip.reads%len(Chip.values)] & 0xFFFFFF; Chip.reads+=1
            s.bit=(s.cur>>(24-s.n))&1 if s.n<=24 else 1
        if v==0 and s.level==1 and s.n==25: s.n=0
        if v is not None: s.level=v
    def dout(s): return 0 if s.n==0 else s.bit
chip=Chip()
def Pin(n,mode=None):
    return chip.sck if n==26 else chip.dout if n==25 else None
class PinF:
    OUT=1; IN=0
    def __new__(c,n,mode=None): return Pin(n)
class Asleep(BaseException): pass          # a real board never comes back from deepsleep()
slept=[]; cause={'now':1}; fed=[]
def deepsleep(ms): slept.append(ms); raise Asleep
class WDT:
    def __init__(s,timeout): fed.append(timeout)
    def feed(s): fed.append(0)
mod('machine',Pin=PinF,disable_irq=lambda:0,enable_irq=lambda s:None,deepsleep=deepsleep,WDT=WDT,
    reset_cause=lambda:cause['now'],PWRON_RESET=1,WDT_RESET=3,DEEPSLEEP_RESET=4)
probe={'answers':True}
class DS:
    def __init__(s,o):pass
    def scan(s): return [b'x'] if probe['answers'] else []
    def convert_temp(s):
        if not probe['answers']: raise OSError('nobody on the wire')
    def read_temp(s,r): return 18.5
mod('ds18x20',DS18X20=DS); mod('onewire',OneWire=lambda p:p)
# the clock of the ESP32: seconds since 1 January 2000, and zero after a power cut
DAY2000=946684800; true=time.time()
if time.gmtime(0)[0]==2000: true+=DAY2000
board={'clock':0}
real=time
def gmtime(s=None): return real.gmtime((board['clock'] if s is None else s)+(DAY2000 if real.gmtime(0)[0]==1970 else 0))
mod('time',time=lambda:board['clock'],gmtime=gmtime,sleep_ms=real.sleep_ms,sleep_us=real.sleep_us,ticks_ms=real.ticks_ms,ticks_diff=real.ticks_diff)
net={'up':False,'tries':0}; ntp={'up':True}
class WLAN:
    def __init__(s,i):pass
    def active(s,x):pass
    def connect(s,a,b): net['tries']+=1
    def isconnected(s): return net['up']
def settime():
    if not ntp['up']: raise OSError('no answer')
    board['clock']=int(true)-DAY2000
mod('network',WLAN=WLAN,STA_IF=0); mod('ntptime',settime=settime)
sent=[]; fail={'on':False}
class C:
    def __init__(s,name,broker,user=None,password=None): assert (name,broker,user,password)==('north','c','north','d')
    def connect(s):pass
    def disconnect(s):pass
    def publish(s,t,m,qos=0):
        assert qos==1
        if fail['on']: raise OSError('broker gone')
        sent.append((t,m))
mod('umqtt'); mod('umqtt.simple',MQTTClient=C)
mod('config',SSID='a',PASSWORD='b',BROKER='c',HIVE='north',MQTT_PASSWORD='d')
sys.path.insert(0,'ch23')
from hx711 import HX711
Chip.values=[0,1,-1,8388607,-8388608,123456,-654321]
h=HX711(chip.sck,chip.dout)
got=[h.read() for _ in Chip.values]
assert got==Chip.values,got
assert chip.n==0
Chip.values=[1000,1002,9999,1001,998]; Chip.reads=0
assert h.median()==1001
h.sleep(); assert chip.level==1
try: os.remove('queue.jsonl')
except OSError: pass
src=open('ch23/main.py').read().replace('timeout_s=15','timeout_s=1')
def boot(why=4):
    global true
    chip.level=0; chip.n=0; cause['now']=why
    try: exec(src,{'__name__':'m'})
    except Asleep: pass
    board['clock']+=900; true+=900                     # a quarter of an hour of sleep
def queue(): return [json.loads(l) for l in open('queue.jsonl')] if 'queue.jsonl' in os.listdir() else []
def sent_times(): return [json.loads(m)['t'] for t,m in sent]
good=lambda t: abs(t-true)<3700

net['up']=True; boot(1)                                # first start: no idea what time it is
assert len(sent)==1 and good(sent_times()[0]),sent     # yet the row carries the right one
assert not queue()
net['up']=False; boot(); boot()                        # router off: two rows wait on the board
assert len(sent)==1 and len(queue())==2 and all(good(r['t']) for r in queue()),queue()
net['up']=True; fail['on']=True; boot(); assert len(sent)==1 and len(queue())==3
fail['on']=False; boot()
assert len(sent)==5 and not queue(),sent               # nothing lost, nothing twice
board['clock']-=7*60; boot()                           # the board's clock has drifted by seven minutes
boot(); assert abs(sent_times()[-1]-(true-900))<5      # and was put right when it last sent
ntp['up']=False; boot(); assert good(sent_times()[-1]) # no time server: the board keeps its own time
probe['answers']=False; boot()
assert json.loads(sent[-1][1])['temp'] is None and json.loads(sent[-1][1])['raw']==1001   # a dead probe costs the temperature and not the weight
n=len(sent); boot(3); assert len(sent)==n              # after a hang it sleeps first
assert set(slept)=={900000} and len(slept)==10,slept
assert fed.count(60000)==9
for t,m in sent: print(t,m)
print('driver and node OK')
