"""Squeeze a reading into 12 bytes instead of 90 bytes of JSON."""
import struct

FORMAT = "<IiHh"        # time, raw weight, battery mV, temperature

def pack(row):
    temp = -32768 if row["temp"] is None else round(row["temp"] * 100)
    return struct.pack(FORMAT, row["t"], row["raw"],
                       row["battery"], temp)

def unpack(data):
    t, raw, battery, temp = struct.unpack(FORMAT, data)
    return {"t": t, "raw": raw, "battery": battery,
            "temp": None if temp == -32768 else temp / 100}
