import runpy

import modern_theme
from modern_theme import ModernDisplay, has_departed
from rgbmatrix import RGBMatrix, RGBMatrixOptions

display = runpy.run_path("rpi-metro-display.py")
get_destination = display["get_destination"]
module_globals = get_destination.__globals__


def label(name, short="Short"):
    return get_destination({"Destination": short, "DestinationName": name})


assert label("New Carrollton", "NewCrltn") == "NewCrltn", "classic keeps the short name"

module_globals["theme"] = "modern"
assert label("Shady Grove") == "Shady Grove"
assert label("No Passenger") == "No Passenger"
assert label("Vienna/Fairfax-GMU") == "Vienna"
assert label("Franconia-Springfield") == "Franconia"
assert label("New Carrollton") == "Short"
assert label(None) == "Short"

options = RGBMatrixOptions()
options.chain_length = 4
matrix = RGBMatrix(options=options)


BACKGROUND = modern_theme.BACKGROUND
screen = ModernDisplay(matrix, "/fonts/6x10.bdf")


def pixel(x, y):
    offset = (y * 128 + x) * 3
    return tuple(matrix.pixels[offset:offset + 3])


def is_empty(start, end):
    return all(pixel(x, y) in (BACKGROUND, (0, 0, 0)) for y in range(32) for x in range(start, end))


# "--" is an unidentified train, "No" is a No Passenger train without a car count
screen.show_trains([("RD", "8", "W" * 12, "88"), ("--", "6", "W" * 12, "88"), ("No", "", "W" * 12, "88")])
assert is_empty(19, 21), "gap between badge and car count"
assert is_empty(26, 28), "gap between car count and destination"
assert is_empty(99, 103), "gap between destination and minutes"
assert pixel(8, 5) == (255, 0, 0) and pixel(8, 16) == (255, 255, 255) and pixel(8, 27) == BACKGROUND
assert all(pixel(x, y) == (0, 0, 0) for x in range(128) for y in (10, 21)), "dark line between rows"


def first(minutes, dest="Largo"):
    return [("SV", "8", dest, minutes)]


assert has_departed(first("BRD"), first("4")) and has_departed(first("ARR"), first("4"))
assert has_departed(first("BRD"), first("ARR")), "the next train is already arriving"
assert has_departed(first("BRD"), first("BRD", "Vienna"))
assert not has_departed(first("ARR"), first("BRD")) and not has_departed(first("BRD"), first("BRD"))
assert not has_departed(first("1"), first("4")), "a delay is not a departure"
assert not has_departed([], first("BRD")) and not has_departed(first("BRD"), [])

frames = []
modern_theme.time.sleep = lambda seconds: frames.append(bytes(matrix.pixels))
before = [("RD", "8", "Gone", "BRD"), ("OR", "8", "Second", "3"), ("SV", "6", "Third", "9")]
after = [("OR", "8", "Second", "3"), ("SV", "6", "Third", "9"), ("GR", "8", "Fourth", "15")]
row_bytes = 128 * 3

screen.show_trains(before)
start = bytes(matrix.pixels)
screen.show_trains(after)
end = bytes(matrix.pixels)

screen.slide_out_departed(before[0], after, alert_follows=True)
assert frames[0] == start
screen.scroll_alert(after, "Hi")
assert len(frames) == 11 + 128 - 13 + 12, "scrolls until the last letter is under the icon"
assert all(frame[:22 * row_bytes] == end[:22 * row_bytes] for frame in frames[11:]), "trains stay put"
assert frames[11] == frames[-1] != frames[60], "message starts and ends out of sight"
screen.lower_alert_bar(after)
assert frames[-1] == end

screen.slide_out_departed(before[0], after, alert_follows=False)
assert bytes(matrix.pixels) == end

frames.clear()
screen.raise_alert_bar(before)
assert all(frame[:22 * row_bytes] == start[:22 * row_bytes] for frame in frames), "a waiting train is not removed"
print("ok")
