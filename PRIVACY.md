# Privacy — Hub Utilitaires

This page describes exactly what Hub Utilitaires (repository `Mr-Aurevo-X/Hub-Utilitaires-Linux`,
Flatpak `org.mraurevox.HubUtilitaires`) sends over the network, what it stores on your computer,
and how to remove it.

## Summary

- The publisher (Mr-Aurevo-X) runs **no server** for this app and receives **no data** from it.
- There is **no telemetry**, no analytics, no crash reporting and no account.
- Everything runs on your computer. **By default the app makes no network connection at all.**
- Any connection to the internet reveals at least your **public IP address** to the server that is
  contacted, plus normal HTTP data (time of the request, User-Agent).

## Network connections

### Only if you turn it on

| When | Host | What is sent | How to turn it on or off |
|------|------|--------------|--------------------------|
| Each time the app starts, **only if you ticked the update check** (off by default) | `api.github.com` | A read-only request for the latest release of `Mr-Aurevo-X/Hub-Utilitaires-Linux`, with the User-Agent `HubUtilitaires/<version>`. Nothing is downloaded or installed: if a newer version exists, a dialog shows the commands to download and install it yourself. | Preferences → **Notify on startup**, or `"auto_update_on_startup"` in the settings file (below). |
| When you click **Check for updates** | `api.github.com` | The same request, once. | — |

The update check runs in the background with a 15-second timeout, accepts only HTTPS, and only
the GitHub addresses of this repository.

No tool uses the network: search, rename, batch jobs, disk map, hash, images, PDF, file tools,
color picker and the workshop (text, encode, JWT decoding, generators, passwords, QR) all work
offline. Passwords, PINs and passphrases are generated on your computer with Python's `secrets`
module and are never stored.

### Opened in your browser or another app (the app sends nothing itself)

`discord.com` (contact button) and the GitHub release page, only when you click them. These sites
apply their own privacy policies. Crypto donation addresses are only copied to your clipboard.
Opening a search result uses your desktop's default application for that file.

### Local only

- The app opens no network port.
- The color picker uses the desktop portal (`org.freedesktop.portal.Screenshot.PickColor`): the
  picked color stays on your computer.
- In the Flatpak, reading a QR code from an image runs `zbarimg` on your system if it is installed.

## What is stored on your computer

Native install (source checkout or `install.sh`):

| Location | Content |
|----------|---------|
| `~/.config/Mr-Aurevo-X/hubs/utilitaires/settings.json` | Language, update check on/off, last folder and page, recent and favorite folders, pinned searches, search limit, sidebar state. |
| `~/.config/Mr-Aurevo-X/hubs/utilitaires/.migrated` | Empty file: settings from an older version were copied once. |
| `~/.config/Mr-Aurevo-X/cross-hub/` | Only when you send files to Hub-Dev: the list of file paths to compare. |
| `~/.config/hub-utilitaires/theme.json` | Theme preset and colors, if you change them. |
| `~/.local/share/hub-utilitaires/launch.log` | Start-up log (display, session type, errors). No file names from your work. |
| `~/.local/share/hub-utilitaires/rename-undo.json` | The last batch rename (old and new file paths), for **Undo**. |
| `~/.local/share/hub-utilitaires/rename-presets.json` | Rename presets you saved. |
| `~/.local/share/hub-utilitaires/snippets.json`, `ops.log` | Library files kept for compatibility; no page of this app writes them today. |
| Files and folders you choose | Output of rename, duplicates moves, PDF, images, archives, QR, CSV and text exports. |

Flatpak: the settings and data folders above are inside
`~/.var/app/org.mraurevox.HubUtilitaires/` (`config/` and `data/`), except `launch.log` and
`theme.json`, which go to the same paths in your home folder. In a native install, settings from
older versions (`~/.config/hub-utilitaires/`, `~/.config/mraurevox-kit/`) are copied once and left
in place.

## How to remove everything

1. Flatpak: `flatpak uninstall --user --delete-data org.mraurevox.HubUtilitaires`.
   Native install: `bash ~/.local/share/hub-utilitaires/uninstall.sh`.
2. Delete `~/.config/Mr-Aurevo-X/hubs/utilitaires/`, `~/.config/hub-utilitaires/` and
   `~/.local/share/hub-utilitaires/`. Delete `~/.config/Mr-Aurevo-X/` if no other Mr-Aurevo-X app
   uses it.
3. Delete any file you saved with the tools.

## Contact

Questions: open an issue on <https://github.com/Mr-Aurevo-X/Hub-Utilitaires-Linux/issues>.
Security problems: see [SECURITY.md](SECURITY.md).
