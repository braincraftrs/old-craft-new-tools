"""Joins the Wi-Fi, sets the clock and sends messages. ESP32."""
import gc, time
import network
import ntptime
from umqtt.simple import MQTTClient

NAME, PASSWORD = "your network", "its password"
BROKER = "192.168.1.20"      # the computer that collects the messages
USER, SECRET = "coop", "the password you gave it at the broker"
DEVICE = "door"              # a name of its own for every board


def join(wait=15):
    """True when the board is on the Wi-Fi. Gives up after wait seconds."""
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    if not wifi.isconnected():
        try:
            wifi.connect(NAME, PASSWORD)
        except OSError:
            pass                 # it's still trying from the last time
    for _ in range(wait * 5):
        if wifi.isconnected():
            return True
        time.sleep_ms(200)
    return False


def set_clock():
    """Fetches world time from the internet. False if it didn't work."""
    try:
        if join():
            ntptime.settime()
            return True
    except OSError:
        pass
    return False


def wait_for_clock():
    """Tries every minute until the clock is right. After a power cut
    the router often needs longer to start than this board."""
    told = False
    while not set_clock():
        if not told:
            told = tell(DEVICE.upper() + ": no time yet, so I do nothing")
        time.sleep(60)


def tell(text):
    """Prints a message and sends it if it can. It never stops the
    program that called it, whatever happens to the network."""
    print(text)
    try:
        if not join():
            print("  (not sent: no Wi-Fi)")
            return False
        broker = MQTTClient(DEVICE, BROKER, user=USER, password=SECRET)
        broker.connect(timeout=10)       # no answer in time is an error
        broker.publish("coop/" + DEVICE, text, qos=1)
        broker.disconnect()
        return True
    except Exception as error:
        print("  (not sent: %s)" % error)
        gc.collect()                     # closes what is left half open
        return False
