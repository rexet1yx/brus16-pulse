import sys
sys.path.insert(0, "Brus-16")
from tools.brus16_lib import *

# Прямоугольник задаётся флагом, координатами, размерами и цветом.
def box(x, y, w, h, color):
    return [1, x, y, w, h, rgb(color)]

scene = (
    box(0, 0, 640, 480, 0x10162e)
    + box(80, 52, 480, 16, 0x303955)
    + box(80, 52, 0, 16, 0xffc857)  # серия попаданий
    + box(76, 222, 488, 36, 0x414c73)
    + box(280, 206, 80, 68, 0x16b990)
    + box(80, 192, 8, 96, 0xfff4da)
)
r = make_rects()
save_game("game.bin", f"""
def main():
    i = 0
    while i < {len(scene)}:
        poke({RECT_MEM} + i, picture[i])
        i += 1
    score = 0
    x = 80
    speed = 4
    previous = 0
    while 1:
        poke({r[5].x}, x)
        wait()
        button = peek({KEY_MEM + KEY_A})
        if button & (previous == 0):
            if (x >= 280) & (x <= 352):
                score += 1
                speed = 4 + score
            else:
                score = 0
                speed = 4
            poke({r[2].w}, score * 96)
            x = 80
        else:
            x += speed
            if (x >= 552) | (x <= 80):
                speed = -speed
        previous = button
        if score == 5:
            while peek({KEY_MEM + KEY_DOWN}) == 0:
                wait()
            score = 0
            poke({r[2].w}, 0)
            speed = 4
picture = {scene}
""")

