import calendar
import datetime
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageFont
from time_layer import (VN_TZ, contrast, hour_of, ink_for_rows, local_now,
                        make_background, row_color, sky_colors, text_style)
from ve_lich import tao_hinh_nen_lich


class TimeLayerTests(unittest.TestCase):
    def test_time_and_midnight(self):
        self.assertEqual(local_now().utcoffset(), datetime.timedelta(hours=7))
        self.assertEqual(hour_of(datetime.datetime(2026, 12, 24, 6, 30, tzinfo=VN_TZ)), 6.5)
        self.assertEqual(sky_colors(0), sky_colors(24))
        self.assertNotEqual(sky_colors(6), sky_colors(12))
        self.assertNotEqual(sky_colors(12), sky_colors(18))
        self.assertNotEqual(sky_colors(18), sky_colors(22))
        for minute in range(1440):
            a = sky_colors(minute / 60)
            b = sky_colors((minute + 1) / 60)
            self.assertLessEqual(max(abs(x-y) for c, d in zip(a,b) for x,y in zip(c,d)), 2)

    def test_text_contrast_all_minutes(self):
        height = 2532
        font = ImageFont.truetype("font.ttf", 32)
        countdown = ImageFont.truetype("font.ttf", 45)
        spans = set()
        for month in range(1, 13):
            bbox = font.getbbox(calendar.month_abbr[month])
            y = 790 + ((month - 1) // 3) * 350
            spans.add((y + bbox[1], y + bbox[3], "text"))
        for label in ("0d left", "7d left", "364d left"):
            bbox = countdown.getbbox(label)
            spans.add((2150 + bbox[1], 2150 + bbox[3], "today"))
        for minute in range(1440):
            colors = sky_colors(minute / 60)
            for top, bottom, role in spans:
                style = text_style(colors, height, top, bottom, role)
                ratio = min(contrast(style["fill"], row_color(colors, y / (height - 1)))
                            for y in range(top, bottom + 1))
                if "stroke_fill" in style:
                    self.assertGreaterEqual(contrast(style["fill"], style["stroke_fill"]), 4.5)
                    self.assertEqual(style["stroke_width"], 1)
                else:
                    self.assertGreaterEqual(ratio, 4.5)

    def test_semantic_dot_contrast_sampled_every_five_minutes(self):
        height = 2532
        ys = [850 + block * 350 + week * 38
              for block in range(4) for week in range(6)]
        for minute in range(0, 1440, 5):
            colors = sky_colors(minute / 60)
            for y in ys:
                for role in ("past", "today", "red", "green", "orange"):
                    ink = ink_for_rows(colors, height, y - 10, y + 10, role, 3)
                    ratio = min(contrast(ink, row_color(colors, row / (height-1)))
                                for row in range(y-10, y+11))
                    self.assertGreaterEqual(ratio, 3, (minute, y, role))
                future = ink_for_rows(colors, height, y-8, y+8, "future", 3)
                self.assertNotEqual(future[:3], row_color(colors, y/(height-1)))

    def test_calendar_geometry_and_semantics_at_four_times(self):
        with tempfile.TemporaryDirectory() as tmp:
            for hour in (6, 12, 18, 22):
                # February puts all future zoning roles into the rendered image.
                now = datetime.datetime(2026, 2, 17, hour, tzinfo=VN_TZ)
                path = Path(tmp) / f"{hour}.png"
                tao_hinh_nen_lich(now, path)
                with Image.open(path) as im:
                    self.assertEqual(im.size, (1170, 2532))
                    self.assertEqual(im.mode, "RGBA")
                    bg = make_background(*im.size, hour)
                    colors = sky_colors(hour)
                    for month in range(1, 13):
                        first, count = calendar.monthrange(2026, month)
                        for d in range(1, count + 1):
                            cell = first + d - 1
                            x = 131 + ((month-1) % 3)*340 + (cell % 7)*38
                            y = 850 + ((month-1) // 3)*350 + (cell // 7)*38
                            self.assertNotEqual(im.getpixel((x,y)), bg.getpixel((x,y)))
                            date = datetime.date(2026, month, d)
                            if date < now.date():
                                role, radius = "past", 8
                            elif date == now.date():
                                role, radius = "today", 10
                            elif datetime.date(2026, 4, 17) <= date <= datetime.date(2026, 5, 16) or datetime.date(2026, 11, 9) <= date <= datetime.date(2026, 12, 8):
                                role, radius = "red", 8
                            elif datetime.date(2026, 3, 19) <= date <= datetime.date(2026, 4, 16) or datetime.date(2026, 7, 14) <= date <= datetime.date(2026, 8, 12):
                                role, radius = "green", 8
                            elif datetime.date(2026, 2, 17) <= date <= datetime.date(2026, 3, 18):
                                role, radius = "orange", 8
                            else:
                                role, radius = "future", 8
                            self.assertEqual(im.getpixel((x,y)), ink_for_rows(colors, 2532, y-radius, y+radius, role, 3))
                            self.assertEqual(im.getpixel((x+radius+2,y)), bg.getpixel((x+radius+2,y)))
                    self.assertEqual(im.getpixel((0,0)), bg.getpixel((0,0)))


if __name__ == "__main__":
    unittest.main()
