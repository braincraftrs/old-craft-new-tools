# Old Craft, New Tools: the programs

These are the programs of the four books in the series *Old Craft, New Tools* by Ewan Beavers, as printed in the first editions of December 2026. Each book has a folder of its own, sorted by chapter, and the files have the same names as in the book.

| Book | Folder | Some of what's in it |
|---|---|---|
| Beekeeping | [beekeeping](beekeeping) | a colony through the year, mite counts, a hive scale, alerts |
| Peppers | [peppers](peppers) | sowing dates, the catalogue of 286 varieties, a warm seed tray, a pot that waters itself |
| Greenhouses | [greenhouses](greenhouses) | the sums for frame, heat and light, a climate station, watering, a server that keeps the readings |
| Chickens | [chickens](chickens) | the price of an egg, 18 breeds, the size of a coop, an automatic door, an egg counter |

## How to download them

You don't need an account.

1. Press the green button **Code** above the list of files, then **Download ZIP**.
2. Unpack the file. You get one folder with the four folders of the books inside.
3. Open the folder of your book and read the README file in it. It lists the programs and shows how to start each one.

Where a book says "the code folder", it means the folder of that book, for example `beekeeping`.

## What you need

The programs that do sums run on any computer with Python, which is free at [python.org](https://www.python.org). Version 3.11 or newer runs those of all four books. A few need extra packages, and the README file of the book names them.

The programs for the devices run on a small board, in most projects an ESP32 with MicroPython. The book says which board and which parts you need.

## Before you build a device

- **No device program has run on a real board yet.** They were tested on a computer, against pretend hardware. Expect to correct something.
- **Read the red boxes in the book first.** They say what can go wrong, how to prevent it, and when to call an electrician, a vet or a doctor. The programs don't repeat these warnings.
- **Try every device on the table,** with nothing alive depending on it, and watch it for some days before you trust it.
- **Never let a program be the only thing that keeps an animal, a plant or a person safe.** A sensor grows old, a cable comes loose and a battery runs flat, while the last reading still looks fine. Go and look every day, as if the device weren't there.
- **Leave mains wiring to an electrician.** Keep mains voltage away from water, damp and animals.

## Rights

Programs © 2026 Ewan Beavers. They're free to download, and you're welcome to change them for your own use. The data in `chickens/data` that comes from the Open Images collection has its own licences, which [chickens/README.md](chickens/README.md) names.
