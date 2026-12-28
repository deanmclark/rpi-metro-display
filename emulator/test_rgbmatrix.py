from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics

options = RGBMatrixOptions()
options.chain_length = 4
matrix = RGBMatrix(options=options)
assert (matrix.width, matrix.height) == (128, 32)


def lit():
    return {(i // 3 % 128, i // 3 // 128) for i in range(0, len(matrix.pixels), 3) if any(matrix.pixels[i:i + 3])}


white = graphics.Color(255, 255, 255)
font = graphics.Font()
font.LoadFont("/fonts/6x10.bdf")

assert graphics.DrawText(matrix, font, 0, 7, white, "LN") == 12
# "L" is a full-height stem with a foot resting just above the baseline
assert {(x, y) for x, y in lit() if x < 6} == {(0, y) for y in range(7)} | {(x, 6) for x in range(5)}

matrix.Clear()
graphics.DrawText(matrix, font, 126, 7, white, "L")
assert lit() and all(x >= 126 for x, y in lit()), "text must clip at the edge, not wrap"

matrix.Clear()
graphics.DrawLine(matrix, 4, 2, 7, 2, white)
assert lit() == {(4, 2), (5, 2), (6, 2), (7, 2)}
print("ok")
