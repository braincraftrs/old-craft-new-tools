"""Modbus RTU over RS485: the language of industrial sensors."""
from time import sleep_ms, ticks_ms, ticks_diff

def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ 0xA001 if crc & 1 else crc >> 1
    return bytes([crc & 0xFF, crc >> 8])

class Modbus:
    def __init__(self, uart, enable):
        self.uart, self.enable = uart, enable     # enable: talk or listen

    def ask(self, address, first, count, function=3, timeout_ms=300):
        """Read `count` registers. Returns signed numbers."""
        q = bytes([address, function, first >> 8, first & 0xFF, 0, count])
        self.uart.read()                          # drop old bytes
        self.enable(1)
        self.uart.write(q + crc16(q))
        self.uart.flush()                         # wait until it is out
        self.enable(0)
        want, got = 5 + 2 * count, b""
        start = ticks_ms()
        while len(got) < want:
            got += self.uart.read() or b""
            if ticks_diff(ticks_ms(), start) > timeout_ms:
                raise OSError("no answer from %d" % address)
            sleep_ms(2)
        if crc16(got[:want - 2]) != got[want - 2:want]:
            raise OSError("garbled answer from %d" % address)
        if got[0] != address or got[1] != function:
            raise OSError("wrong answer from %d" % address)
        out = [got[3 + 2 * i] << 8 | got[4 + 2 * i] for i in range(count)]
        return [n - 65536 if n > 32767 else n for n in out]

def soil_probe(bus, address):
    """Common order for cheap probes. Check the sheet of yours."""
    water, temp, ec = bus.ask(address, 0, 3)
    return {"water": water / 10, "t": temp / 10, "ec": ec / 1000}
