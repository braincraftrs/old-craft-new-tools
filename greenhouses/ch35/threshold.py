"""How sure should the model be before it bothers you?"""

def alarms(plants, sick_share, finds, false_rate):
    """Returns true alarms, false alarms and missed plants."""
    sick = plants * sick_share
    return (sick * finds, (plants - sick) * false_rate,
            sick * (1 - finds))

def week_cost(true, false, missed, look=0.25, loss=12.0):
    """look: your minute per plant in euro. loss: a missed plant that
    infects its neighbours."""
    return (true + false) * look + missed * loss

SETTINGS = [  # threshold, finds this share, false alarms (your test!)
    (0.30, .97, .20), (0.50, .92, .08), (0.70, .84, .03),
    (0.90, .65, .008), (0.99, .35, .001)]

if __name__ == "__main__":
    for share in (0.002, 0.05):
        print(f"{share:.1%} of 300 plants are sick")
        print("  threshold  alarms  of them real  missed  cost")
        for level, finds, false_rate in SETTINGS:
            t, f, m = alarms(300, share, finds, false_rate)
            print(f"  {level:9.2f}{t + f:8.1f}{t / (t + f):14.0%}"
                  f"{m:8.1f}{week_cost(t, f, m):6.1f}")
