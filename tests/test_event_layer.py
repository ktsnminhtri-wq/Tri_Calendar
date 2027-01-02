import calendar
import datetime as dt
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageFont
from event_layer import (FIXED, TET, MID_AUTUMN, select_theme,
                         render_background, choose_ink, contrast, SEASONS)
from ve_lich import tao_hinh_nen_lich


class SeasonalTests(unittest.TestCase):
    def test_calendar_rules(self):
        self.assertGreaterEqual(len(FIXED), 40)
        self.assertEqual(select_theme(dt.date(2026,12,25))[0].title,"Christmas Day")
        for y, (m,d) in TET.items():
            center=dt.date(y,m,d)
            for offset in (-2,0,4):
                self.assertIn("Tet",select_theme(center+dt.timedelta(days=offset))[0].title)
        for y,(m,d) in MID_AUTUMN.items():
            self.assertEqual(select_theme(dt.date(y,m,d))[0].title,"Mid-Autumn Festival")
        for y in range(2026,2040):
            mondays=[dt.date(y,10,d) for d in range(1,8) if dt.date(y,10,d).weekday()==0]
            # Local festival windows intentionally win an overlap.
            lunar = dt.date(y,*MID_AUTUMN[y]) if y in MID_AUTUMN else None
            expected = "Mid-Autumn Festival" if lunar and abs((mondays[0]-lunar).days)<=1 else "World Architecture Day"
            self.assertEqual(select_theme(mondays[0])[0].title,expected)
        self.assertEqual(select_theme(dt.date(2033,6,10))[0].title,"Summer")
        self.assertFalse(select_theme(dt.date(2027,6,9))[1])

    def test_render_geometry_and_text(self):
        samples=[dt.date(2026,12,25),dt.date(2027,2,6),dt.date(2027,4,22),
                 dt.date(2027,10,4),dt.date(2027,9,15),dt.date(2027,6,9),
                 dt.date(2028,2,29)]
        with tempfile.TemporaryDirectory() as temp:
            for day in samples:
                bg,theme,event=render_background(day)
                path=Path(temp)/f"{day}.png"
                tao_hinh_nen_lich(day,path)
                with Image.open(path) as im:
                    self.assertEqual(im.size,(1170,2532))
                    self.assertEqual(im.mode,"RGBA")
                    self.assertEqual(im.getpixel((0,0)),bg.getpixel((0,0)))
                    count=0
                    for m in range(1,13):
                        first,days=calendar.monthrange(day.year,m)
                        for d in range(1,days+1):
                            cell=first+d-1
                            x=131+(m-1)%3*340+cell%7*38
                            y=850+(m-1)//3*350+cell//7*38
                            self.assertNotEqual(im.getpixel((x,y)),bg.getpixel((x,y)))
                            count+=1
                            if dt.date(day.year,m,d)<day:
                                self.assertGreaterEqual(contrast(im.getpixel((x,y)),bg.getpixel((x,y))),3)
                            if dt.date(day.year,m,d)==day:
                                self.assertGreaterEqual(contrast(im.getpixel((x,y)),bg.getpixel((x,y))),3)
                    self.assertEqual(count,366 if calendar.isleap(day.year) else 365)
                    for m in range(1,13):
                        font=ImageFont.truetype("font.ttf",32)
                        text=calendar.month_abbr[m]
                        b=font.getbbox(text)
                        x=131+(m-1)%3*340+228-(b[2]-b[0])+8
                        y=790+(m-1)//3*350
                        box=(x+b[0],y+b[1],x+b[2],y+b[3])
                        ink=choose_ink(bg,box,(180,183,190),[(245,245,245),(0,0,0)])
                        region=bg.crop(box).convert("RGB")
                        self.assertGreaterEqual(min(contrast(ink,c) for c in set(region.getdata())),4.5)

    def test_ordinary_daily_variation(self):
        # Six consecutive ordinary days rotate through all six existing shapes.
        for start, season in ((dt.date(2027, 1, 2), "winter"),
                              (dt.date(2027, 4, 1), "spring"),
                              (dt.date(2027, 7, 1), "summer"),
                              (dt.date(2027, 11, 1), "autumn")):
            days = [start + dt.timedelta(days=i) for i in range(6)]
            themes = [select_theme(day) for day in days]
            self.assertTrue(all(not is_event for _, is_event in themes))
            self.assertEqual(len({theme.motif for theme, _ in themes}), 6)
            self.assertTrue(all(theme.colors == SEASONS[season].colors
                                for theme, _ in themes))
        a, _, _ = render_background(dt.date(2027, 1, 2), (292, 633))
        b, _, _ = render_background(dt.date(2027, 1, 3), (292, 633))
        self.assertNotEqual(a.tobytes(), b.tobytes())

    def test_deterministic(self):
        day=dt.date(2027,4,22)
        a,_,_=render_background(day,(292,633))
        b,_,_=render_background(day,(292,633))
        self.assertEqual(a.tobytes(),b.tobytes())
        c,_,_=render_background(dt.date(2027,4,23),(292,633))
        self.assertNotEqual(a.tobytes(),c.tobytes())


if __name__=="__main__":
    unittest.main()
