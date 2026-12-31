"""Draw the tiny walking girl and export assets/walk.gif and walk-mobile.gif.

    python tools/make_sprite.py

Needs Pillow. She is drawn one rectangle at a time, 24x32 pixels plus the open
laptop she carries, and walks to and fro across a wide scene with a thought
bubble over her head. The scene is enlarged with nearest-neighbour so every
edge stays hard. The README shows the wide file at half its size, so she stands
128px tall. Phones get a narrower scene, so she stays big there too.
"""
from pathlib import Path

from PIL import Image, ImageOps

WIDTH, HEIGHT = 40, 32
LEFT = 8  # empty columns behind her, so that her middle is the canvas middle
SCALE = 8
FRAME_MS = 80
PAUSE_MS = 1100  # she stops to think at each end of the walk
BLINK_MS = 140
THOUGHT = "hi! i'm swastika"
MARGIN = 18  # from her middle to the edge of the scene when she stops
ASSETS = Path(__file__).resolve().parent.parent / "assets"
# File name and walk cycles in each direction.
SCENES = {"walk.gif": 12, "walk-mobile.gif": 5}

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
    "shell": (176, 184, 196),   # laptop
    "shell_dark": (104, 112, 128),
    "screen": (120, 214, 232),
    "code": (240, 252, 255),    # lines of text on the screen
}
INDEX = {name: i for i, name in enumerate(COLOURS)}

# One entry per frame. Legs are (hip x, foot x, lift): feet stay on the bottom
# row unless lifted. "up" raises the body 1px as the legs pass each other, and
# "hair" slides the hair tips by 1px. The planted leg slides back while the
# other swings forward; halfway through the cycle the legs swap over.
PLANTED = [(12, 14, 0), (11, 12, 0), (11, 10, 0), (10, 9, 0)]
SWINGING = [(9, 7, 0), (9, 7, 2), (10, 9, 3), (11, 12, 2)]
UP = [0, 0, 1, 1]
HAIR = [0, 0, -1, -1]
FRAMES = [
    {"near": near, "far": far, "up": up, "hair": hair}
    for nears, fars in ((PLANTED, SWINGING), (SWINGING, PLANTED))
    for near, far, up, hair in zip(nears, fars, UP, HAIR)
]
STANDING = {"near": (9, 9, 0), "far": (12, 12, 0), "up": 0, "hair": 0}

# How far she moves going into each frame above, and into standing still. This
# matches the planted foot, so her shoes grip the ground instead of sliding.
STEPS = [2, 2, 2, 1] * 2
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
        x += LEFT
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

    # Open laptop, side on: the screen leans away from her at the far end.
    for row in range(9):
        x = 22 + row // 3
        top = y + 18 - row
        box(x, top, 5, 1, "shell_dark")
        if 0 < row < 8:
            box(x + 1, top, 3, 1, "screen")
        if row in (2, 4, 6):
            box(x + 1, top, 2, 1, "code")
    box(14, y + 19, 12, 1, "shell")
    box(14, y + 20, 12, 1, "shell_dark")

    # Arm: shoulder, elbow, then a forearm and hand under the laptop.
    box(11, y + 15, 2, 4, "red_dark")
    box(11, y + 19, 3, 2, "red_dark")
    box(12, y + 21, 5, 1, "red_dark")
    box(17, y + 21, 3, 1, "skin")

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


def draw_scene(pose, middle, facing_left, bubble, width):
    """Her, standing at column middle, with the bubble over her head."""
    lift = bubble.height + 4  # room for the trail of dots
    scene = Image.new("P", (width, lift + HEIGHT), INDEX["clear"])

    def dot(cx, y, size):
        scene.paste(INDEX["rim"], (cx, y + 1, cx + size, y + size - 1))
        scene.paste(INDEX["rim"], (cx + 1, y, cx + size - 1, y + size))
        scene.paste(INDEX["cream"], (cx + 1, y + 1, cx + size - 1, y + size - 1))

    girl = draw_frame(pose)
    if facing_left:
        girl = ImageOps.mirror(girl)
    # Near the edges the bubble stops and she walks on underneath it.
    x = min(max(middle - bubble.width // 2, 0), width - bubble.width)
    scene.paste(bubble, (x, 0))
    scene.paste(girl, (middle - WIDTH // 2, lift))
    # Two dots beside her head lead up to the bubble.
    if facing_left:
        dot(middle - 14, bubble.height + 1, 4)
        dot(middle - 11, bubble.height + 6, 3)
    else:
        dot(middle + 10, bubble.height + 1, 4)
        dot(middle + 8, bubble.height + 6, 3)
    return scene


def walk(cycles):
    """Yield (pose, x, facing left, milliseconds): over, pause, back, pause."""
    path = [FIRST_STEP]
    for i in range(1, cycles * len(FRAMES)):
        path.append(path[-1] + STEPS[i % len(STEPS)])
    end = path[-1] + LAST_STEP
    blink = {**STANDING, "blink": True}
    for facing_left in (False, True):
        for i, x in enumerate(path):
            pose = FRAMES[i % len(FRAMES)]
            yield pose, end - x if facing_left else x, facing_left, FRAME_MS
        stop = 0 if facing_left else end
        yield STANDING, stop, facing_left, PAUSE_MS
        yield blink, stop, facing_left, BLINK_MS
        yield STANDING, stop, facing_left, PAUSE_MS // 2


def export(name, cycles):
    palette = [channel for rgb in COLOURS.values() for channel in rgb]
    bubble = draw_bubble()
    shots = list(walk(cycles))
    width = max(x for _, x, _, _ in shots) + 2 * MARGIN
    frames = []
    for pose, x, facing_left, _ in shots:
        frame = draw_scene(pose, MARGIN + x, facing_left, bubble, width)
        frame.putpalette(palette)
        size = (frame.width * SCALE, frame.height * SCALE)
        frames.append(frame.resize(size, Image.Resampling.NEAREST))
    out = ASSETS / name
    out.parent.mkdir(exist_ok=True)
    frames[0].save(
        out,
        save_all=True,
        append_images=frames[1:],
        duration=[ms for *_, ms in shots],
        loop=0,  # forever
        transparency=INDEX["clear"],
        disposal=2,  # clear each frame before the next, so no trails
        optimize=False,
    )
    print(f"{out} ({out.stat().st_size} bytes)")
    print(f"show at {frames[0].width // 2}x{frames[0].height // 2}")


def main():
    for name, cycles in SCENES.items():
        export(name, cycles)


if __name__ == "__main__":
    main()
