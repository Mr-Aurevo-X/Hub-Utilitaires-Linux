# Security policy — Hub Utilitaires

## Supported versions

Only the latest release on <https://github.com/Mr-Aurevo-X/Hub-Utilitaires-Linux/releases/latest>
receives security fixes. Please check that a problem still exists there before reporting it.

## Reporting a vulnerability

Please report security problems **privately**, never in a public issue, pull request or Discord
message:

1. Open <https://github.com/Mr-Aurevo-X/Hub-Utilitaires-Linux/security/advisories/new>
   (repository → **Security** tab → **Report a vulnerability**).
2. Describe the problem, the app version, your distribution, whether you use the Flatpak or a
   source checkout, and the steps to reproduce. A proof of concept helps, but please do not include
   other people's data.

What to expect: this is a free project maintained by one person in their spare time. You will get
an answer as soon as possible, usually within a few days. Fixes ship as a new release, credited to
you in the release notes if you wish. There is no bug bounty.

## Scope

The app works on your files with your own user rights, so these matter most:

- a value from outside (file or folder name, archive entry, symlink target, SHA256SUMS line, PDF or
  image metadata) reaching a command line as code;
- a file operation that escapes the folder you chose (archive extraction, rename, move of
  duplicates) or silently loses a file;
- a way to leave the Flatpak sandbox other than the documented `flatpak-spawn --host` calls
  (below);
- network traffic other than what [`PRIVACY.md`](PRIVACY.md) describes.

Out of scope: problems that need an attacker who already runs code as your user, the intended
features themselves (they change what you ask them to change), and modified builds from other
sources.

## Design notes

- Every external program is started with an argument list, never through a shell string.
- Archive extraction refuses absolute paths, `..` and any target outside the destination folder,
  and never writes symlinks.
- Batch rename checks every target before moving anything and puts files back if a rename fails.
- The app opens no network port. The only request it can make on its own is the update check,
  which is **off by default** and only accepts `api.github.com` / `github.com` over HTTPS for this
  repository (owner `Mr-Aurevo-X` or `MrAurevo`).
- Flatpak permissions: Wayland/X11, GPU, your home folder (it is a file tool), network (update
  check only) and `org.freedesktop.Flatpak`. The last one lets the app run a few host commands
  through `flatpak-spawn --host` (`zbarimg` to read a QR code, `flatpak info`); see `AUDIT.md`.
