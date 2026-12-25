"""Time on air of one LoRa message (Semtech AN1200.13)."""
from math import ceil

def airtime_ms(payload, sf, bandwidth=125_000, preamble=8, cr=1):
    """payload: all bytes, with the 13 that LoRaWAN adds."""
    symbol = 2 ** sf / bandwidth * 1000
    slow = 1 if sf >= 11 and bandwidth == 125_000 else 0
    top = 8 * payload - 4 * sf + 28 + 16       # CRC on, header on
    body = 8 + max(ceil(top / (4 * (sf - 2 * slow))) * (cr + 4), 0)
    return (preamble + 4.25 + body) * symbol

if __name__ == "__main__":
    size = 12 + 13
    print("12 bytes of data   one message   per day at 96    fair use")
    for sf in range(7, 13):
        ms = airtime_ms(size, sf)
        total = ms * 96 / 1000
        print(f"SF{sf:<16}{ms:8.0f} ms{total:13.1f} s"
              f"{'ok' if total <= 30 else 'too much':>14}")
