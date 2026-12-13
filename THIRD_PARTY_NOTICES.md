# Third-party notices

Hub Utilitaires is licensed under GPL-3.0-or-later (see `LICENSE`).
The Flatpak bundle (`org.mraurevox.HubUtilitaires.flatpak`) ships the Python packages below.
The GNOME runtime (`org.gnome.Platform`) is installed separately from Flathub and is not part of
the bundle. Each component stays under its own license; all of them are compatible with
GPL-3.0-or-later.

The versions are the ones found in the Flatpak build on the GNOME 51 runtime; `requirements.txt`
and the Flatpak manifest give the accepted ranges.

## Bundled in the Flatpak

| Package | Version | License | Source |
|---|---|---|---|
| Pillow | 12.3.0 | MIT-CMU | https://python-pillow.org/ |
| pypdf | 6.21.4 | BSD-3-Clause | https://github.com/py-pdf/pypdf |
| PyYAML | 6.0.4 | MIT | https://github.com/yaml/pyyaml |
| segno | 1.6.6 | BSD-3-Clause | https://github.com/heuer/segno |
| cryptography (PDF AES encryption, for pypdf) | 51.0.1 | Apache-2.0 OR BSD-3-Clause | https://github.com/pyca/cryptography |
| cffi (cryptography dependency) | 2.1.1 | MIT-0 | https://github.com/python-cffi/cffi |
| pycparser (cffi dependency) | 3.12 | BSD-3-Clause | https://github.com/eliben/pycparser |

## Provided by the GNOME runtime (Flatpak) or by your distribution (source checkout)

| Component | License | Source |
|---|---|---|
| CPython 3.14 | PSF-2.0 | https://www.python.org/ |
| GTK 4 | LGPL-2.1-or-later | https://gtk.org/ |
| libadwaita | LGPL-2.1-or-later | https://gitlab.gnome.org/GNOME/libadwaita |
| PyGObject | LGPL-2.1-or-later | https://gitlab.gnome.org/GNOME/pygobject |

## Optional host tool

`zbarimg` (ZBar, LGPL-2.1-or-later) is used to read QR codes when it is installed on the host. It
is not bundled.

## Online service

GitHub (`api.github.com`) answers the optional update check. It is a third-party service, not a
bundled component, and its own terms apply; see `PRIVACY.md` for what is sent.

The full license texts of these components are available at the source links above and inside
each package's distribution.
