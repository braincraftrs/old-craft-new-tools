"""'I know' quietens the alarms about plants, never the one about people."""
from alarms import Alarms

said = []
alarms = Alarms(lambda level, text, minute: said.append((text, minute)))
for minute in range(180):
    alarms.check({"t": 5, "rh": 50, "level": 1, "co": 80}, minute)
    if minute == 35:                       # somebody presses both buttons
        alarms.seen("too cold for tomatoes", minute)
        alarms.seen("carbon monoxide", minute)
cold = [m for text, m in said if text == "too cold for tomatoes"]
gas = [m for text, m in said if text == "carbon monoxide"]
assert cold == [20, 35, 155, 170], cold    # two hours of silence
assert gas == list(range(0, 180, 15)), gas
print("alarms OK: carbon monoxide can't be silenced")
