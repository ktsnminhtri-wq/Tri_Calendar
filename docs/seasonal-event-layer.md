# TRI Calendar — Seasonal & Event Layer V1

An original generative collection based on sculptural geometry, quiet pigments,
layered folds, ribbons, orbital shapes and fine grain. No Apple/Google wallpaper
assets, remote image library, AI API or new dependency. The artwork is generated
by the existing Pillow workflow, deterministically for a date. Regular seasonal
art changes daily: six existing geometric motifs rotate with the seasonal palette,
and the date determines placement, mirroring, rotation and grain. Cultural event
art overrides the season and retains its original rendering.

![Rendered previews](seasonal-preview.jpg)

- 42 selected fixed-date observances, World Architecture Day (first Monday in
  October), Tết and Mid-Autumn Festival (Vietnam lunar date table 2026–2032).
  Approximately 45 event concepts plus four seasonal defaults; shared
  procedural art families, not 45 individually hand-drawn assets.
- Tết theme spans two days before through four days after Lunar New Year;
  Mid-Autumn spans one day before and after. These are aesthetic windows,
  not holiday entitlement periods. Table dates beyond 2032 require maintenance.
- Event name appears below the original countdown; no label on ordinary days.
- Original image size, positions, radius, weekday alignment, and output name.
  The TRI calendar now selects the current year automatically (leap years too);
  the 2026 and 2027 personal color intervals are explicitly defined and are not
  extrapolated to subsequent years. Sally also selects the current year; its design is unchanged.
- GitHub workflow stays at 00:01 Vietnam time. Existing iPhone automation and
  image URL do not need changes after merge.

## Preview
```sh
python -m pip install Pillow
python ve_lich.py --date 2026-12-25 --output /tmp/christmas.png
python ve_lich.py --date 2027-02-06 --output /tmp/tet.png
python ve_lich.py --date 2027-10-04 --output /tmp/architecture.png
python -m unittest discover -s tests -v
```

## Calendar references
- UN observances: https://www.un.org/en/observances/list-days-weeks
- UNESCO World Art Day: https://www.unesco.org/en/days/world-art
- International Design Day: https://www.theicod.org/en/activities/international-design-day
- Architecture: https://www.uia-architectes.org/en/architecture-events/world-architecture-days/
- Vietnam lunar dates: https://amlichvn.net/en/festivals/tet-nguyen-dan/
  and https://amlichvn.net/en/festivals/mid-autumn-festival/

Actual lock-screen clock placement, wallpaper crop and aesthetics need a device
check. The code update does not change the committed production PNGs or workflow;
new images are generated at the next scheduled update.
