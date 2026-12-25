"""Does a device pay? In money rarely. In time, sometimes."""

# name, parts in euros (the middle of the chapter's table), hours to
# build and test, minutes it saves a day
DEVICES = [("climate monitor", 36, 3, 0),
           ("automatic door", 70, 10, 6),
           ("water and feed watch", 51, 5, 1),
           ("winter light", 46, 3, 0),
           ("egg counter, one nest", 39, 6, 0),
           ("sprout watering", 75, 5, 6),
           ("sprouting cabinet", 53, 6, 0),
           ("head count camera", 131, 10, 1),
           ("predator watch", 131, 4, 0)]
EGG_MONEY = 1100 * 0.35      # a year's eggs from six hens, at shop price


if __name__ == "__main__":
    print("device                 parts  build  saves a year  time back")
    money = hours = 0
    for name, parts, build, minutes in DEVICES:
        saved = minutes * 365 / 60
        back = "never" if not saved else "%.1f years" % (build / saved)
        print("%-22s %4d   %3d h  %8.0f h    %s"
              % (name, parts, build, saved, back))
        money, hours = money + parts, hours + build
    print("all of them: %d in parts, %d hours of building" % (money, hours))
    print("a year of eggs from six hens is worth about %d" % EGG_MONEY)
