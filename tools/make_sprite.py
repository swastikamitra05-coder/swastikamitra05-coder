"""Draw the tiny walking girl and export assets/walk.gif.

    python tools/make_sprite.py

Needs Pillow. She is drawn at 24x32 pixels, one rectangle at a time, and walks
to and fro across a wider scene with a thought bubble over her head. The scene
is enlarged 4x with nearest-neighbour so every edge stays hard. The README
shows it at half the file's size, so she stands 64px tall, twice the size she
was drawn at.
"""
from pathlib import Path

from PIL import Image, ImageOps

WIDTH, HEIGHT = 24, 32
SCALE = 4
FRAME_MS = 160
PAUSE_MS = 1100  # she stops to think at each end of the walk
BLINK_MS = 140
THOUGHT = "hi! i'm swastika"
CYCLES = 4  # walk cycles in each direction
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
    "cream": (255, 241, 200),   # inside of the thought bubble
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
STANDING = {"near": (9, 9, 0), "far": (12, 12, 0), "up": 0, "arm": 0, "hair": 0}

# How far she moves going into each frame above, and into standing still. This
# matches the planted foot, so her shoes grip the ground instead of sliding.
STEPS = [4, 3, 4, 3]
FIRST_STEP = LAST_STEP = 3

# Only the letters she needs. Each is 7 pixels tall.
FONT = {
    "h": ("#...", "#...", "###.", "#..#", "#..#", "#..#", "#..#"),
    "i": ("#", ".", "#", "#", "#", "#", "#"),
    "!": ("#", "#", "#", "#", "#", ".", "#"),
    "'": ("#", "#", ".", ".", ".", ".", "."),
    "m": (".....", ".....", "####.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "s": ("....", "....", ".###", "#...", ".##.", "...#", "###."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "a": ("....", "....", ".##.", "...#", ".###", "#..#", ".###"),
    "t": (".#.", ".#.", "###", ".#.", ".#.", ".#.", ".##"),
    "k": ("#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"),
    " ": ("..",) * 7,
}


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
    if pose.get("blink"):
        box(11, y + 8, 2, 2, "skin")
        box(16, y + 8, 2, 2, "skin")
    return img


def draw_bubble():
    """A small cloud with THOUGHT inside it."""
    text_width = sum(len(FONT[c][0]) + 1 for c in THOUGHT) - 1
    width, height = text_width + 14, 19
    puffs = [(2, 4, width - 4, height - 8), (4, 2, width - 8, height - 4)]
    for x in range(8, width - 16, 14):  # bumps along the top and bottom
        puffs += [(x, 1, 9, 2), (x + 3, height - 3, 9, 2)]
    inside = {
        (x + i, y + j) for x, y, w, h in puffs for i in range(w) for j in range(h)
    }
    img = Image.new("P", (width, height), INDEX["clear"])
    for x, y in inside:
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if (x + dx, y + dy) not in inside:
                img.putpixel((x + dx, y + dy), INDEX["rim"])
    for spot in inside:
        img.putpixel(spot, INDEX["cream"])
    x = (width - text_width) // 2
    for letter in THOUGHT:
        for row, line in enumerate(FONT[letter]):
            for column, mark in enumerate(line):
                if mark == "#":
                    img.putpixel((x + column, 6 + row), INDEX["hair"])
        x += len(FONT[letter][0]) + 1
    return img


def draw_scene(pose, x, facing_left, bubble, distance):
    """Her and her bubble, x pixels into a walk of the given distance."""
    lift = bubble.height + 4  # room for the trail of dots
    scene = Image.new("P", (bubble.width + distance, lift + HEIGHT), INDEX["clear"])

    def dot(cx, y, size):
        scene.paste(INDEX["rim"], (cx, y + 1, cx + size, y + size - 1))
        scene.paste(INDEX["rim"], (cx + 1, y, cx + size - 1, y + size))
        scene.paste(INDEX["cream"], (cx + 1, y + 1, cx + size - 1, y + size - 1))

    girl = draw_frame(pose)
    if facing_left:
        girl = ImageOps.mirror(girl)
    scene.paste(bubble, (x, 0))
    middle = x + bubble.width // 2
    scene.paste(girl, (middle - WIDTH // 2, lift))
    # Two dots beside her head lead up to the bubble.
    if facing_left:
        dot(middle - 14, bubble.height + 1, 4)
        dot(middle - 11, bubble.height + 6, 3)
    else:
        dot(middle + 10, bubble.height + 1, 4)
        dot(middle + 8, bubble.height + 6, 3)
    return scene


def walk():
    """Yield (pose, x, facing left, milliseconds): over, pause, back, pause."""
    path = [FIRST_STEP]
    for i in range(1, CYCLES * len(FRAMES)):
        path.append(path[-1] + STEPS[i % len(STEPS)])
    end = path[-1] + LAST_STEP
    blink = {**STANDING, "blink": True}
    for facing_left in (False, True):
        for i, x in enumerate(path):
            yield FRAMES[i % 4], end - x if facing_left else x, facing_left, FRAME_MS
        stop = 0 if facing_left else end
        yield STANDING, stop, facing_left, PAUSE_MS
        yield blink, stop, facing_left, BLINK_MS
        yield STANDING, stop, facing_left, PAUSE_MS // 2


def main():
    palette = [channel for rgb in COLOURS.values() for channel in rgb]
    bubble = draw_bubble()
    shots = list(walk())
    distance = max(x for _, x, _, _ in shots)
    frames = []
    for pose, x, facing_left, _ in shots:
        frame = draw_scene(pose, x, facing_left, bubble, distance)
        frame.putpalette(palette)
        size = (frame.width * SCALE, frame.height * SCALE)
        frames.append(frame.resize(size, Image.Resampling.NEAREST))
    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(
        OUT,
        save_all=True,
        append_images=frames[1:],
        duration=[ms for *_, ms in shots],
        loop=0,  # forever
        transparency=INDEX["clear"],
        disposal=2,  # clear each frame before the next, so no trails
        optimize=False,
    )
    print(f"{OUT} ({OUT.stat().st_size} bytes)")
    print(f"show at {frames[0].width // 2}x{frames[0].height // 2}")


if __name__ == "__main__":
    main()
