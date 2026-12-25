"""Alarms that don't depend on the thing they watch.
Runs on the greenhouse computer; the listener lives somewhere else."""
import time
import urllib.request

CHECK_IN = "https://example.org/your-secret-check-in-address"

def alive(url=CHECK_IN, tries=3):
    """Say 'still here'. When this stops, the OTHER side wakes you."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=10) as answer:
                return answer.status == 200
        except OSError:
            time.sleep(5 * (n + 1))
    return False

class Watcher:
    """The other side: any cheap server, or a friend's Raspberry Pi."""
    def __init__(self, send, limit=900):
        self.send, self.limit = send, limit
        self.last, self.warned = time.time(), False

    def check_in(self, now=None):
        self.last, self.warned = now or time.time(), False

    def look(self, now=None):
        silent = (now or time.time()) - self.last
        if silent > self.limit and not self.warned:
            self.warned = True
            self.send("greenhouse silent for %d minutes" % (silent / 60))
