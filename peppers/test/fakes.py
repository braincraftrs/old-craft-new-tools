"""Pretend hardware, so the ESP32 programs can run on a computer."""
import sys, time, types
clock = [0.0]
time.sleep = lambda s: clock.__setitem__(0, clock[0] + s)
time.sleep_ms = lambda ms: clock.__setitem__(0, clock[0] + ms / 1000)
class Pin:
    OUT = 1; pins = {}
    def __init__(self, n, mode=None, value=0): self.n, self.v = n, value; Pin.pins[n] = self; self.on_time = 0
    def value(self, v=None):
        if v is None: return self.v
        self.v = int(v)
    def on(self): self.v = 1; self.t = clock[0]
    def off(self):
        if self.v: self.on_time += clock[0] - self.t
        self.v = 0
class ADC:
    ATTN_11DB = 3; source = staticmethod(lambda: 2000)
    def __init__(self, pin, atten=None): pass
    def read_uv(self): return int(ADC.source() * 1000)
class WDT:
    last = None
    def __init__(self, timeout): WDT.last = self; self.timeout, self.t, self.longest = timeout / 1000, clock[0], 0.0
    def feed(self): self.longest = max(self.longest, clock[0] - self.t); self.t = clock[0]
class DS:
    temp = staticmethod(lambda: 20.0)
    def __init__(self, bus): pass
    def scan(self): return [b"x"]
    def convert_temp(self): pass
    def read_temp(self, p): return DS.temp()
m = types.ModuleType("machine"); m.Pin, m.ADC, m.WDT = Pin, ADC, WDT
o = types.ModuleType("onewire"); o.OneWire = lambda p: None
d = types.ModuleType("ds18x20"); d.DS18X20 = DS
sys.modules.update(machine=m, onewire=o, ds18x20=d)
