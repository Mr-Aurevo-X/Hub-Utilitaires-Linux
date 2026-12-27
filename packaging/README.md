# Packaging Hub Utilitaires

- `make dist` → `dist/MrAurevoX_Kit-<version>.tar.gz` (archive locale des sources, jamais publiée ; nom de fichier historique)
- `make flatpak` → `dist/org.mraurevox.HubUtilitaires.flatpak`
- `bash packaging/publish-flatpak-release.sh` — publie le `.flatpak` sur `Mr-Aurevo-X/Hub-Utilitaires-Linux` (seul canal de publication)

Ne jamais `gh release delete` sur Gest / Crypto Tracker.
