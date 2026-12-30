"""Draw the tiny walking girl and export assets/walk.gif.

    python tools/make_sprite.py

Needs Pillow. She is drawn at 24x32 pixels, one rectangle at a time, then
enlarged 4x with nearest-neighbour so every edge stays hard. The README shows
the file at 48x64, exactly twice the size she was drawn at.
"""
from pathlib import Path

from PIL import Image

WIDTH, HEIGHT = 24, 32
SCALE = 4
FRAME_MS = 160
OUT = Path(__file__).resolve().parent.parent / "assets" / "walk.gif"

# Index 0 is transparent. Change a colour here and it changes in every frame.
COLOURS = {
    "clear": (255, 0, 255),
    "rim": (122, 84, 66),       # hair edge: keeps dark hair visible in dark mode
    "hair": (46, 28, 24),
    "skin": (232, 184, 146),
    "eye": (98, 48, 20),
    "red": (200, 48, 44),
    "red_dark": (150, 32, 36),  # arm and hem
    "jeans": (62, 104, 168),
    "jeans_dark": (42, 74, 128),  # the leg further away
    "yellow": (226, 170, 40),
}
INDEX = {name: i for i, name in enumerate(COLOURS)}

# One entry per frame. Legs are (hip x, foot x, lift): feet stay on the bottom
# row unless lifted. "up" raises the body 1px as the legs pass each other.
# "arm" and "hair" slide the hand and the hair tips sideways by 1px.
FRAMES = [
    {"near": (12, 14, 0), "far": (9, 7, 0), "up": 0, "arm": -1, "hair": 0},
    {"near": (11, 11, 0), "far": (10, 9, 2), "up": 1, "arm": 0, "hair": -1},
    {"near": (9, 7, 0), "far": (12, 14, 0), "up": 0, "arm": 1, "hair": 0},
    {"near": (10, 9, 2), "far": (11, 11, 0), "up": 1, "arm": 0, "hair": -1},
]


def draw_frame(pose):
    img = Image.new("P", (WIDTH, HEIGHT), INDEX["clear"])

    def box(x, y, w, h, colour):
        img.paste(INDEX[colour], (x, y, x + w, y + h))

    def leg(hip, foot, lift, colour):
        knee = (hip + foot) // 2
        box(hip, 23, 3, 2, colour)
        box(knee, 25, 3, 2, colour)
        box(foot, 27 - lift, 3, 3, colour)
        box(foot, 30 - lift, 4, 2, "yellow")

    y = 1 - pose["up"]  # everything above the legs moves together

    leg(*pose["far"], "jeans_dark")
    leg(*pose["near"], "jeans")

    # Long hair behind her back, with tips that trail by 1px.
    tip = 4 + pose["hair"]
    box(4, y + 3, 6, 15, "rim")
    box(5, y + 3, 5, 15, "hair")
    box(tip, y + 18, 5, 3, "rim")
    box(tip + 1, y + 18, 4, 2, "hair")

    # Body.
    box(8, y + 14, 8, 8, "red")
    box(8, y + 21, 8, 1, "red_dark")
    box(9, y + 22, 6, 2, "jeans")

    # Arm: shoulder, then a sleeve and hand that swing.
    hand = 11 + pose["arm"]
    box(11, y + 15, 2, 2, "red_dark")
    box(hand, y + 17, 2, 2, "red_dark")
    box(hand, y + 19, 2, 1, "skin")

    # Square head: hair block, then the face cut into it.
    box(5, y, 13, 1, "rim")
    box(4, y + 1, 15, 4, "rim")
    box(5, y + 1, 13, 5, "hair")
    box(8, y + 5, 11, 9, "skin")
    box(8, y + 5, 2, 9, "hair")
    box(10, y + 5, 4, 1, "hair")
    box(18, y + 5, 1, 1, "rim")

    # Two large brown eyes, and nothing else.
    box(11, y + 8, 2, 3, "eye")
    box(16, y + 8, 2, 3, "eye")
    return img


def main():
    palette = [channel for rgb in COLOURS.values() for channel in rgb]
    frames = []
    for pose in FRAMES:
        frame = draw_frame(pose)
        frame.putpalette(palette)
        frames.append(
            frame.resize((WIDTH * SCALE, HEIGHT * SCALE), Image.Resampling.NEAREST)
        )
    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(
        OUT,
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_MS,
        loop=0,  # forever
        transparency=INDEX["clear"],
        disposal=2,  # clear each frame before the next, so no trails
        optimize=False,
    )
    print(f"{OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
