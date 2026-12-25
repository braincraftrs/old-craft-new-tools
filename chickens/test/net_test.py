"""A good network and four bad ones, for ch26/net.py."""
import sys
sys.path[:0] = ["test", "ch26"]
import fakes, net
from fakes import clock

if __name__ == "__main__":
    print("all well:")
    print("  clock set:", net.set_clock())
    print("  sent:", net.tell("DOOR: can't shut. Go and look, now"))
    fakes.MQTTClient.there = False
    print("the computer that collects messages is off:")
    print("  sent:", net.tell("FILL THE DRINKER"))
    fakes.WLAN.there, fakes.MQTTClient.there = False, True
    print("the router is off:")
    print("  clock set:", net.set_clock())
    print("  sent:", net.tell("DAMP: open the vents, find the wet litter"))
    print("after a power cut the router needs four minutes:")
    fakes.WLAN.asked = clock.is_set = False      # the board starts afresh
    start = clock.now

    def tick(t):
        fakes.WLAN.there = t - start > 240
    clock.tick = tick
    net.wait_for_clock()
    print("  the clock was right after %.1f minutes, and the year is %d"
          % ((clock.now - start) / 60, clock.gmtime()[0]))
    print("arrived:", [text for topic, text in fakes.MQTTClient.got])
