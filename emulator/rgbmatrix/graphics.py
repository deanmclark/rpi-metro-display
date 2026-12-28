class Color:
    def __init__(self, red=0, green=0, blue=0):
        self.red, self.green, self.blue = red, green, blue


class Font:
    def LoadFont(self, path):
        self.glyphs = {}
        with open(path) as f:
            for line in f:
                fields = line.split()
                if not fields:
                    continue
                if fields[0] == "ENCODING":
                    code = int(fields[1])
                elif fields[0] == "DWIDTH":
                    advance = int(fields[1])
                elif fields[0] == "BBX":
                    width, height, x_offset, y_offset = map(int, fields[1:5])
                elif fields[0] == "BITMAP":
                    rows = [next(f).strip() for _ in range(height)]
                    bitmap = [bin(int(row, 16))[2:].zfill(len(row) * 4)[:width] for row in rows]
                    self.glyphs[code] = (advance, x_offset, y_offset, bitmap)


def DrawText(canvas, font, x, y, color, text):
    # The real binding takes C ints, so it accepts floats and truncates them
    x, y = int(x), int(y)
    start = x
    for char in text:
        glyph = font.glyphs.get(ord(char)) or font.glyphs.get(0xFFFD)
        if glyph is None:
            continue
        advance, x_offset, y_offset, bitmap = glyph
        top = y - len(bitmap) - y_offset
        for row, bits in enumerate(bitmap):
            for column, bit in enumerate(bits):
                if bit == "1":
                    canvas.SetPixel(x + x_offset + column, top + row, color.red, color.green, color.blue)
        x += advance
    return x - start


def DrawLine(canvas, x0, y0, x1, y1, color):
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for step in range(steps + 1):
        progress = float(step) / (steps or 1)
        canvas.SetPixel(int(round(x0 + (x1 - x0) * progress)), int(round(y0 + (y1 - y0) * progress)),
                        color.red, color.green, color.blue)
