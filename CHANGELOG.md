# Changelog

All notable changes to Hub Utilitaires (Linux). Releases are Flatpak bundles on
[GitHub Releases](https://github.com/Mr-Aurevo-X/Hub-Utilitaires-Linux/releases).

## 1.1.8 — 2026-12-27

- The title bar shows the app name and its version. The author is displayed as Mr-Aurevo.
- The update button uses an icon that every theme has.
- Disk map: sizes use KiB, MiB and GiB in English (they kept the French units).
- Update check: keeps working after the repository moves from `Mr-Aurevo-X` to `MrAurevo`. Links under these two owners only are accepted, and the redirect GitHub sends after the move is followed.
- Removed the old tarball update channel and its packaging files: the app never used them and their repository no longer exists.

## 1.1.7 — 2026-12-13

### Fixed
- **PDF encrypt / decrypt (AES) failed in the Flatpak**: `cryptography` was missing from the bundle. It is now bundled.
- **Sidebar**: folding and unfolding a group left dotted vertical lines between groups (GTK 4.24 GPU renderers). Fixed in the theme CSS.
- **File page** did not open (`TypeError` in `scrolled()`); inspect, zip/tar and archive diff are reachable again.
- **Batch rename** with "Overwrite": two selected files renamed to the same name no longer overwrite each other; duplicate targets are refused; a failure midway rolls back.
- Update dialog crashed when the GitHub reply had no `html_url`.
- "flatpak info" button now runs on the host from inside the Flatpak.
- Broken-symlink scan no longer crashes on symlink loops.
- `install.sh` without rsync forgot `ui_kit/`.

### Changed
- **GNOME 51 runtime** (was 49, end of life).
- **The update check is opt-in**: off by default, no network connection at startup. It reads this repository's latest release only.
- Removed the unused `org.freedesktop.Notifications` permission.
- README in English; legal files (NOTICE, PRIVACY, SECURITY, TERMS, THIRD_PARTY_NOTICES, TRADEMARK) aligned with the Windows app.
- Tests no longer touch the real `~/.config`; new tests for password generation, hashing, batch file operations and rename safety.

## 1.1.6 — 2026-09-20

- Support tab: Discord and crypto addresses; PayPal/Revolut removed.
