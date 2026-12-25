"""MLX90614 infrared thermometer: how warm is the leaf itself?"""

def pec(data):
    """The SMBus checksum that this chip adds to every answer."""
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc << 1) ^ 0x07 if crc & 0x80 else crc << 1
            crc &= 0xFF
    return crc

class MLX90614:
    def __init__(self, i2c, address=0x5A):
        self.i2c, self.address = i2c, address

    def celsius(self, register):
        a = self.address
        raw = self.i2c.readfrom_mem(a, register, 3)
        if pec(bytes([a << 1, register, a << 1 | 1]) + raw[:2]) != raw[2]:
            raise OSError("bad checksum")
        return (raw[1] << 8 | raw[0]) * 0.02 - 273.15

    def leaf(self):
        return self.celsius(0x07)

    def case(self):
        return self.celsius(0x06)
