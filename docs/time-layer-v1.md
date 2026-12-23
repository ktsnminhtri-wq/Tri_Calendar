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
Sally generator and committed wallpapers are unchanged. The workflow adds
six daytime refreshes for TRI while keeping Sally's midnight generation and
manual dispatch behavior.

## Schedule (Vietnam UTC+7)

| GitHub target | iPhone Shortcut suggested |
| --- | --- |
| 00:01 (TRI + Sally) | 00:25 (existing daily refresh) |
| 05:20 | 05:45 |
| 06:50 | 07:15 |
| 11:50 | 12:15 |
| 15:50 | 16:15 |
| 17:50 | 18:15 |
| 20:50 | 21:15 |

All phone automations may call the same existing shortcut with the same URL.
Scheduled GitHub Actions run only on the default branch; schedules may be
delayed, so allow a buffer (not a guaranteed exact delivery time). Until the
experimental branch is merged, the production schedule remains unchanged.
The PNG itself is static. Actual iOS lock-screen clock placement and contrast
need a device check.
