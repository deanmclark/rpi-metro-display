import runpy

from rgbmatrix import RGBMatrix, RGBMatrixOptions

display = runpy.run_path("rpi-metro-display.py")
get_destination = display["get_destination"]
module_globals = get_destination.__globals__


def label(name, short="Short"):
    return get_destination({"Destination": short, "DestinationName": name})


assert label("New Carrollton", "NewCrltn") == "NewCrltn", "classic keeps the short name"

module_globals["theme"] = "modern"
assert label("New Carrollton") == "New Carrollton"
assert label("Vienna/Fairfax-GMU") == "Vienna"
assert label("Franconia-Springfield") == "Franconia-Spr."
assert label("Mt Vernon Sq 7th St-Convention Center") == "Short"
assert label(None) == "Short"

options = RGBMatrixOptions()
options.chain_length = 4
matrix = RGBMatrix(options=options)


def column_range_is_dark(start, end):
    return not any(any(matrix.pixels[(y * 128 + start) * 3:(y * 128 + end) * 3]) for y in range(32))


display["draw_display"](matrix, "/fonts/6x10.bdf", ["RD", "GR", "YL"], [], ["W" * 14] * 3, ["88"] * 3)
assert column_range_is_dark(11, 14), "gap between badge and destination"
assert column_range_is_dark(98, 103), "gap between destination and minutes"
for gap in (10, 21):
    assert not any(matrix.pixels[gap * 128 * 3:(gap + 1) * 128 * 3]), "gap between rows"
print("ok")
