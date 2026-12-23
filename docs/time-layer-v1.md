# Time Layer V1 — experimental branch

TRI Calendar still generates a static 1170 × 2532 PNG using Pillow. The
background is interpolated from eight sky keyframes across a 24-hour loop.
Generation defaults to Vietnam local time (UTC+7, consistent with the existing
calendar date logic). The top is subdued for a white lock-screen clock;
calendar ink adapts to each local gradient row. Month names and countdown aim
for 4.5:1 foreground/background contrast; at rare mid-tone crossings a
one-pixel opposite outline provides a contrast boundary. Future dots remain
intentionally muted; special date categories retain their semantic hues.

![Four rendered previews](time-layer-preview.jpg)

## Preview locally without replacing the normal wallpaper

```sh
python -m pip install Pillow
python ve_lich.py --time 06:00 --output /tmp/tri-dawn.png
python ve_lich.py --time 12:00 --output /tmp/tri-day.png
python ve_lich.py --time 18:00 --output /tmp/tri-dusk.png
python ve_lich.py --time 22:00 --output /tmp/tri-night.png
python -m unittest discover -s tests -v
```

The normal command `python ve_lich.py` retains its output filename.
The year, dates, zone logic, day-of-week alignment, grid dimensions, countdown,
Sally generator, committed wallpapers and GitHub Actions workflow are
unchanged.

**Limitations:** the PNG does not animate. The existing schedule runs once a day
(at 00:01 Vietnam time), so it would normally generate a night palette. A
future production rollout needs a separate decision on refresh frequency and
how the phone retrieves and applies the wallpaper. No scheduled job or
production deployment is introduced by this branch. Actual iOS lock-screen
clock placement and contrast need a device check.
