# X Watch

Desktop-wallpaper versions of Gulf Watch, Ukraine Watch and China Watch, for Lively Wallpaper.

- `gulf/`, `ukraine/`, `china/`: `index.html` is the wallpaper page, `data.json` its data.
- `data.json` is written by the scheduled task "X-Watch wallpaper sync" from each watch's briefings.
- `src.html` is the claude.ai page each wallpaper is built from; `python3 tools/build.py` rebuilds `index.html`.
- The header shows when the data was last synced: amber after 14 h, red ("OUT OF DATE") after 26 h.
