import runpy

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


BACKGROUND = (0, 0, 115)


def pixel(x, y):
    offset = (y * 128 + x) * 3
    return tuple(matrix.pixels[offset:offset + 3])


def is_empty(start, end):
    return all(pixel(x, y) in (BACKGROUND, (0, 0, 0)) for y in range(32) for x in range(start, end))


# "--" is an unidentified train, "No" is a No Passenger train without a car count
display["draw_display"](matrix, "/fonts/6x10.bdf", ["RD", "--", "No"], ["8", "6", ""], ["W" * 12] * 3, ["88"] * 3)
assert is_empty(19, 21), "gap between badge and car count"
assert is_empty(26, 28), "gap between car count and destination"
assert is_empty(99, 103), "gap between destination and minutes"
assert pixel(8, 5) == (255, 0, 0) and pixel(8, 16) == (255, 255, 255) and pixel(8, 27) == BACKGROUND
assert all(pixel(x, y) == (0, 0, 0) for x in range(128) for y in (10, 21)), "dark line between rows"
print("ok")
