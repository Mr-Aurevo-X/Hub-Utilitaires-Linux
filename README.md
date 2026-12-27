# Hub Utilitaires

A local toolbox for Linux (GTK 4 + libadwaita): file search, batch renaming, batch jobs, disk map, hashes, images, PDF, archives, color picker and a text/password workshop, in one window. Nothing is uploaded.

[![Latest release](https://img.shields.io/github/v/release/MrAurevo/Hub-Utilitaires-Linux?style=flat-square&label=&color=e53935)](https://github.com/MrAurevo/Hub-Utilitaires-Linux/releases/latest)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=flat-square)](LICENSE)
![Platform: Linux (Flatpak)](https://img.shields.io/badge/platform-Linux%20(Flatpak)-informational?style=flat-square)

> **Work in progress.** Renaming, moving duplicates, search and replace and the other actions that
> change your files come **without any warranty**. Check the preview before you apply, and keep a
> backup of what matters. See [TERMS.md](TERMS.md).

![Hub Utilitaires: search page](docs/screenshots/search.png)

*Search page. Example screenshot: all the data shown is made up, nothing in it is real.*

![Hub Utilitaires: map page](docs/screenshots/map.png)

*Map page. Example screenshot: all the data shown is made up, nothing in it is real.*

## Features

- **Explorer**
  - **Search**: by name, content, regex, size and date; export to CSV/JSON; search and replace with a preview.
  - **Rename**: batch rename with tokens (`{n}`, `{date}`, `{hash8}`, EXIF date…), presets, CSV import, a preview and an undo.
  - **Batch**: duplicates (SHA-256), same names, old or large files, empty files and folders, broken symlinks, broken local links in Markdown/HTML, line-ending audit, near-duplicate images, trash peek. Send the results to the other pages.
  - **Map**: clickable disk-usage treemap, CSV export.
- **Media & integrity**
  - **Hash**: SHA-256, SHA-512, BLAKE2b, CRC32 (MD5 and SHA-1 marked legacy), HMAC, compare two files or two folders, write and check `SHA256SUMS`.
  - **Images**: batch resize and convert, PNG icon sets, EXIF view, rotate and strip (GPS included).
  - **PDF**: merge, split, extract pages and images, rotate, reorder, encrypt and decrypt, strip metadata, inventory.
- **File tools**: inspect (MIME by magic bytes, encoding, hexdump), chmod, symlinks, split and join, ZIP and tar.gz create and extract, compare archive members.
- **Studio**
  - **Color picker**: screen picker through the desktop portal, palette, harmonies, contrast check.
  - **Workshop**: text tools, JSON/YAML/XML/CSV, Base64 and URL, JWT decoding (local only), UUIDs, dates and units, cron, `.gitignore`, `.desktop` and QR generators, Markdown preview, and a **password generator** (character classes, no look-alike characters, batches, PIN, passphrase), all generated on your computer.
- French and English interface, switched live.
- No account, no telemetry.

## Install (Flatpak)

You need [Flatpak](https://flatpak.org/setup/) with the Flathub remote. The GNOME 51 runtime is installed from Flathub on the first install.

```bash
rm -f org.mraurevox.HubUtilitaires.flatpak
wget --no-continue -O org.mraurevox.HubUtilitaires.flatpak \
  https://github.com/MrAurevo/Hub-Utilitaires-Linux/releases/download/v1.1.8/org.mraurevox.HubUtilitaires.flatpak
flatpak install --user -y --reinstall ./org.mraurevox.HubUtilitaires.flatpak
wget --no-continue -O INSTALLER-RACCOURCI-FLATPAK.sh \
  https://github.com/MrAurevo/Hub-Utilitaires-Linux/releases/download/v1.1.8/INSTALLER-RACCOURCI-FLATPAK.sh
bash ./INSTALLER-RACCOURCI-FLATPAK.sh
flatpak run org.mraurevox.HubUtilitaires
```

`INSTALLER-RACCOURCI-FLATPAK.sh` only adds the menu shortcut. Releases are published as Flatpak bundles only.

Uninstall: `flatpak uninstall --user --delete-data org.mraurevox.HubUtilitaires`.

## Privacy

- No telemetry, no account, no analytics.
- **By default the app makes no network connection.** The optional update check (Preferences → **Notify on startup**, off by default) reads the latest release from `api.github.com`; **Check for updates** does the same once, on click. Nothing is downloaded or installed: you get the commands to copy. (Version 1.1.6 and earlier had this check on by default.)
- Every tool works offline. The app opens no network port.
- Data: `~/.config/Mr-Aurevo-X/hubs/utilitaires/` and `~/.local/share/hub-utilitaires/` (Flatpak: under `~/.var/app/org.mraurevox.HubUtilitaires/`).

Details: [PRIVACY.md](PRIVACY.md).

## Run from source (development)

You need Python 3.10+, GTK 4, libadwaita and PyGObject from your distribution.

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt pytest
bash LANCER.sh
.venv/bin/python -m pytest -q
```

Build the Flatpak bundle: `make flatpak` (needs `flatpak-builder`). More: [packaging/README.md](packaging/README.md).

## Support the project

If the app saves you time, you can support the author: https://mraurevo.com/#support. Donations are voluntary, not a license fee, and buy no support, update or right; see [TERMS.md](TERMS.md).

## Security

Please report vulnerabilities privately: see [SECURITY.md](SECURITY.md).

## Contributing

Issues are welcome (bugs, ideas); pull requests are not accepted.

## Disclaimer

> [!IMPORTANT]
> **Provided as is, without warranty of any kind.** You use it at your own risk. To the extent permitted by law, the author is not liable for any damage or loss of data.
>
> **The only official downloads are the [releases of this repository](https://github.com/MrAurevo/Hub-Utilitaires-Linux/releases).** The author is not responsible for copies, modified versions or downloads offered anywhere else.

## License

Hub Utilitaires is free software under the GNU General Public License, version 3 or later: GPL-3.0-or-later, see [LICENSE](LICENSE) and [NOTICE](NOTICE). Third-party components are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); names and logos in [TRADEMARK.md](TRADEMARK.md). Terms of use: [TERMS.md](TERMS.md). A short French/English summary is in [LEGAL.md](LEGAL.md).

---

Copyright © 2026 Mr-Aurevo-X · https://mraurevo.com
