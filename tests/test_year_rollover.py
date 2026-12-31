import calendar
import datetime as dt
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw
from event_layer import select_theme
from ve_lich import tao_hinh_nen_lich
from ve_lich_sally import tao_hinh_nen_lich_sally


class YearRolloverTests(unittest.TestCase):
    def test_countdown_and_day_grid(self):
        original_text = ImageDraw.ImageDraw.text
        original_ellipse = ImageDraw.ImageDraw.ellipse
        for render in (tao_hinh_nen_lich, tao_hinh_nen_lich_sally):
            for day, remaining in (
                (dt.date(2026, 12, 31), 0),
                (dt.date(2027, 1, 1), 364),
                (dt.date(2027, 1, 2), 363),
                (dt.date(2028, 1, 1), 365),
            ):
                with self.subTest(renderer=render.__name__, day=day):
                    labels = []
                    dots = []

                    def record_text(draw, xy, text, *args, **kwargs):
                        labels.append(text)
                        return original_text(draw, xy, text, *args, **kwargs)

                    def record_ellipse(draw, xy, *args, **kwargs):
                        dots.append(tuple(xy))
                        return original_ellipse(draw, xy, *args, **kwargs)

                    with tempfile.TemporaryDirectory() as temp:
                        path = Path(temp) / "wallpaper.png"
                        # TRI's background itself also draws ellipses; count
                        # only the exact calendar cell geometry below.
                        with patch.object(ImageDraw.ImageDraw, "text", record_text), \
                             patch.object(ImageDraw.ImageDraw, "ellipse", record_ellipse):
                            render(day, path)
                        self.assertIn(f"{remaining}d left", labels)
                        self.assertEqual(
                            [t for t in labels if t.endswith("d left")],
                            [f"{remaining}d left"],
                        )
                        with Image.open(path) as image:
                            self.assertEqual(image.size, (1170, 2532))
                            self.assertEqual(image.mode, "RGBA")
                            for month in range(1, 13):
                                first, days = calendar.monthrange(day.year, month)
                                for number in range(1, days + 1):
                                    cell = first + number - 1
                                    x = 131 + (month - 1) % 3 * 340 + cell % 7 * 38
                                    y = 850 + (month - 1) // 3 * 350 + cell // 7 * 38
                                    date = dt.date(day.year, month, number)
                                    radius = 10 if date == day else 8
                                    self.assertIn((x-radius, y-radius, x+radius, y+radius), dots)
                                    if render is tao_hinh_nen_lich_sally:
                                        expected = ((255, 110, 150, 255) if date == day else
                                                    (255, 255, 255, 255) if date < day else
                                                    (100, 100, 105, 255))
                                        self.assertEqual(image.getpixel((x, y)), expected)

    def test_new_year_event(self):
        theme, is_event = select_theme(dt.date(2027, 1, 1))
        self.assertTrue(is_event)
        self.assertEqual(theme.title, "New Year's Day")


if __name__ == "__main__":
    unittest.main()
