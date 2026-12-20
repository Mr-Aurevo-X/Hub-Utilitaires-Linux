# Packaging Hub Utilitaires

- `make dist` → `dist/MrAurevoX_Kit-<version>.tar.gz` (nom de fichier historique du canal linux-releases ; produit = Hub Utilitaires)
- `make flatpak` → `dist/org.mraurevox.HubUtilitaires.flatpak`
- `bash packaging/publish-flatpak-release.sh` — publie le `.flatpak` sur `Mr-Aurevo-X/Hub-Utilitaires-Linux` (seul canal de publication)
- `bash packaging/sync-public-readmes.sh` — README hubs (Crypto Tracker + Gest + Hub Utilitaires)

Ne jamais `gh release delete` sur Gest / Crypto Tracker.
