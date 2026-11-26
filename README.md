# STAR! Rejoin Roblox — Termux Edition

Auto-rejoin, VIP servers, low-server join, FPS/graphics control, multi-account and
Discord webhook capture for the Roblox Android client — running straight out of
Termux. No `pyautogui`, no `pygetwindow`, no PC-only deps.

Built by ☠ SYSTEM BREACHED ☠ —◥꧁ SHΔDØW HΛCKΞR ꧂◤
Original script: Olivia — https://discord.gg/ojailbreaks

## Install

```bash
pkg install git -y
git clone https://github.com/Markx755/star-rejoin-termux.git
cd star-rejoin-termux
chmod +x install.sh
./install.sh
```

Then:

```bash
star-rejoin
```

`install.sh` installs Python + Termux:API, pip deps (`psutil`, `requests`,
`discord-webhook`), creates `~/.star` (config, log, accounts), links shared
storage and drops a `star-rejoin` launcher in `$PREFIX/bin`.

Install the **Termux:API app** from F-Droid as well — `termux-screenshot` and
`termux-open-url` need it.

## Requirements

| Need | Why |
|---|---|
| Termux (F-Droid) | runtime |
| Termux:API app | screenshot + launching URLs |
| Python 3 | script |
| `psutil`, `requests`, `discord-webhook` | handled by `install.sh` |
| Roblox app installed | target |

Root is **not** required. FPS/graphics writes fall back to
`~/.star/ClientAppSettings.json` when the Roblox data dir isn't writable.

## Files it writes

```
~/.star/rejoin_cfg.json    settings
~/.star/rejoin.log         run log
~/.star/accounts/*.cookie  saved accounts (chmod 600)
~/.star/accounts/*.json    account metadata
```

## Menu map

| Key | Action |
|---|---|
| 1 / 2 | start / stop auto rejoin |
| 3 | rejoin now |
| 4 | custom join (place id) |
| 5 | join low-population server |
| 6 / 7 | join one / all VIP servers |
| 8 | create VIP server (needs cookie) |
| 9 | launch N instances |
| 10 / 11 | kill / restart Roblox |
| 12 | mute Roblox audio stream |
| 13 / 14 | set FPS / graphics level |
| 20 | screenshot → Discord |
| 21 | find user by username |
| 22 / 23 | start / stop webhook capture loop |
| 24 | test webhook |
| 30 / 31 | start / stop crash watcher |
| 40–43 | list / add / switch / delete accounts |
| 99 | settings |
| 0 | exit |

## Settings (`99`)

`webhook_url`, `game_id`, `rejoin_interval`, `close_every_minutes`,
`webhook_capture_interval`, `fps_cap`, `graphics_level`, `multi_instance`,
`mute_roblox`, `auto_small_screen`, `auto_hide_screen`, `auto_sort_screen`.

## Notes

- Use a throwaway account for anything cookie-based. Cookies are stored in
  plaintext on-device; treat the phone as compromised if the file leaks.
- Auto-rejoin works by watching whether `com.roblox.client` is alive and
  relaunching with `am start`. Aggressive intervals get rate-limited by the
  client — 30s is a sane floor.
- `dumpsys`/`am` calls are best-effort; some ROMs restrict them.

## License

MIT — see `LICENSE`.
