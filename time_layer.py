"""Time-dependent, offline wallpaper palette (RGB interpolation in VN time)."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from PIL import Image

VN_TZ = timezone(timedelta(hours=7))
SKY_STOPS = (
    (0, ((12, 19, 43), (36, 48, 79), (65, 77, 108))),
    (5, ((49, 65, 105), (123, 115, 151), (224, 164, 139))),
    (7, ((111, 165, 207), (205, 218, 228), (255, 222, 177))),
    (12, ((83, 155, 211), (166, 211, 238), (226, 240, 247))),
    (16, ((104, 155, 193), (220, 204, 190), (250, 220, 167))),
    (18, ((65, 75, 126), (190, 120, 145), (250, 172, 111))),
    (20, ((20, 29, 62), (58, 62, 104), (109, 98, 139))),
    (24, ((12, 19, 43), (36, 48, 79), (65, 77, 108))),
)


def local_now():
    return datetime.now(VN_TZ)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def sky_colors(hour):
    hour %= 24
    for (start, a), (end, b) in zip(SKY_STOPS, SKY_STOPS[1:]):
        if start <= hour < end:
            return tuple(mix(x, y, (hour - start) / (end - start)) for x, y in zip(a, b))
    raise ValueError("Invalid time")


def hour_of(now):
    return now.hour + now.minute / 60 + now.second / 3600


def row_color(colors, position):
    position = max(0, min(1, position))
    if position <= 0.5:
        rgb = mix(colors[0], colors[1], position * 2)
    else:
        rgb = mix(colors[1], colors[2], (position - 0.5) * 2)
    # Keep the unoccupied upper area subdued for the phone's white clock.
    # Fade the scrim before the calendar; no panel or geometry changes.
    t = max(0, min(1, (0.34 - position) / 0.20))
    scrim = 0.60 * t * t * (3 - 2 * t)
    return mix(rgb, (0, 0, 0), scrim)


def make_background(width, height, hour):
    colors = sky_colors(hour)
    strip = Image.new("RGB", (1, height))
    strip.putdata([row_color(colors, y / max(1, height - 1)) for y in range(height)])
    return strip.resize((width, height)).convert("RGBA")


@lru_cache(maxsize=8192)
def luminance(rgb):
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((0.2126, 0.7152, 0.0722), rgb[:3]))


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)))
    return (y + 0.05) / (x + 0.05)


INKS = {
    "text": ((22, 26, 38), (245, 245, 250), (0, 0, 0), (255, 255, 255)),
    "past": ((28, 31, 42), (255, 255, 255), (0, 0, 0)),
    "today": ((145, 41, 0), (255, 174, 110), (91, 20, 0), (255, 238, 214)),
    "red": ((135, 18, 38), (255, 136, 153), (65, 0, 13), (255, 228, 233)),
    "green": ((12, 91, 47), (130, 231, 164), (0, 42, 16), (226, 255, 232)),
    "orange": ((116, 78, 0), (255, 211, 109), (53, 30, 0), (255, 246, 215)),
}


def ink_for_rows(colors, height, top, bottom, role, minimum=4.5):
    # Evaluate the entire glyph/dot footprint against the *unpainted* sky.
    backgrounds = [row_color(colors, y / (height - 1))
                   for y in range(max(0, int(top)), min(height - 1, int(bottom)) + 1)]
    if role == "future":
        # Muted by design, but still distinguishable from the background.
        mid = backgrounds[len(backgrounds) // 2]
        base = ink_for_rows(colors, height, top, bottom, "past")[:3]
        return (*mix(mid, base, 0.45), 255)
    candidates = INKS[role]
    scores = [(min(contrast(c, bg) for bg in backgrounds), c) for c in candidates]
    for score, color in scores:
        if score >= minimum:
            return (*color, 255)
    # If a tinted role has no compliant candidate, use the strongest neutral
    # for text. Dots retain the best available semantic tint.
    if minimum >= 4.5 and role != "text":
        scores += [(min(contrast(c, bg) for bg in backgrounds), c)
                   for c in ((0, 0, 0), (255, 255, 255))]
    return (*max(scores)[1], 255)


def text_style(colors, height, top, bottom, role):
    fill = ink_for_rows(colors, height, top, bottom, role)
    worst = min(contrast(fill, row_color(colors, y / (height - 1)))
                for y in range(max(0, int(top)), min(height - 1, int(bottom)) + 1))
    if worst >= 4.5:
        return {"fill": fill}
    # A rare mid-tone crossing may make both black and white marginal across
    # a whole glyph. A 1px opposite outline maintains legibility there.
    outline = (0, 0, 0, 255) if luminance(fill) > 0.5 else (255, 255, 255, 255)
    return {"fill": fill, "stroke_width": 1, "stroke_fill": outline}
