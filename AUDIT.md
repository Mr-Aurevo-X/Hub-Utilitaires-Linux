# Audit Hub Utilitaires Linux — 2026-12-13

Branche `verif/linux-audit`, depuis `main` @ `a2f6148` (version 1.1.6). Machine : CachyOS, Python 3.14, GTK 4 / libadwaita système, Flatpak runtime GNOME 49.

## 1. Ce qui a été vérifié en le lançant

| Vérification | Résultat |
| --- | --- |
| `venv` + `pip install -r requirements.txt` (venv propre, sans paquets système) | OK (PyGObject compilé) |
| `install.sh --skip-deps` dans un HOME jetable, puis `uninstall.sh` | OK |
| `install.sh` **sans rsync** (repli `cp`) | **KO avant correctif** (`ui_kit/` non copié) → corrigé, OK |
| `make dist` | OK (tarball, voir §5 : canal non-Flatpak) |
| `make flatpak` / `packaging/build-flatpak.sh` | OK, bundle 6,1 Mo ; metainfo et .desktop validés (`appstreamcli`, `desktop-file-validate`) |
| App native : ouverture des 10 pages de la sidebar, FR et EN, capture de chaque page | **KO avant correctif** : la page **Fichier** plantait à l'ouverture (TypeError) → corrigé, 10/10 OK |
| App **dans le bac à sable Flatpak** (`flatpak build`, mêmes sockets que le manifest), 10 pages | 1.1.6 publiée : page Fichier KO ; build de cette branche : 10/10 OK |
| Dépendances embarquées dans le Flatpak | Pillow 12.3.0, pypdf 6.21.4, segno 1.6.6, PyYAML présents |
| `pytest` | 100 tests existants OK → **137** tests OK sur la branche |
| Trafic réseau (sockets espionnés pendant le parcours UI) | Vérif MAJ désactivée : **aucune** connexion. Vérif MAJ activée (défaut) : une seule cible, `api.github.com:443` |
| Secrets (historique complet, 35 commits, `gitleaks git`) | Aucune fuite. Seules occurrences : clés d'exemple AWS dans les tests de `secretscan` |

Les tests de l'app n'ont jamais touché le vrai `~/.config` : `tests/conftest.py` isole désormais HOME et XDG pour tous les tests.

## 2. Corrigé sur cette branche

| Commit | Problème | Impact |
| --- | --- | --- |
| `d0b999d` | Renommer + « Écraser » : deux fichiers **sélectionnés** recevant le même nom s'écrasaient l'un l'autre | Perte silencieuse d'un fichier utilisateur |
| `d0b999d` | Renommer : un échec en cours de lot laissait des fichiers cachés `.kit-ren-*.tmp` et aucune annulation n'était enregistrée | Fichiers « disparus » pour l'utilisateur |
| `631b1c1` | Page **Fichier** : `common.scrolled()` refusait `min_content_height` → TypeError, page jamais affichée (présent dans la 1.1.6 publiée) | Fonction annoncée (inspect, zip/tar, diff d'archives) inaccessible |
| `b3e1b19` | `format_update_dialog_body` : nom `PUBLIC_RELEASES` non défini | NameError si la réponse GitHub n'a pas `html_url` |
| `1c8d941` | `flatpak_info` lançait le `flatpak` de l'hôte sans `flatpak-spawn` | Bouton « flatpak info » KO dans le Flatpak |
| `4e478c7` | Liens symboliques en boucle : `RuntimeError` non attrapée (Python < 3.13) | Scan « liens cassés » planté en natif sur Mint/Ubuntu |
| `f6fb129` | `install.sh` sans rsync : `ui_kit/` oublié ; lien Flatpak vers `linux-flatpak-releases` (aucune release Hub Utilitaires là-bas) | App installée impossible à lancer |
| `17c4b77` | Permission Flatpak `org.freedesktop.Notifications` inutilisée | Permission en trop |
| `a1f1966` | README/uninstall : mauvais dossier de config ; COMPAT.md : « dépôt privé », « MAJ auto » (faux) | Documentation trompeuse |
| `7d4169a` | `export_icons`, `auto_rotate_exif`, `compare_images` définis deux fois à l'identique dans `core/resize.py` | Nettoyage, aucun changement de comportement |
| `7312dbc` | `graphify-out/` (1,4 Mo, cache régénéré avec mtimes locales) versionné | Plus suivi par git ; fichiers gardés sur disque, ajoutés au `.gitignore` |
| (runtime) | Flatpak : `cryptography` absent du bundle → **chiffrer/déchiffrer un PDF (AES) échouait** dans le Flatpak (49 comme 51 ; les tests natifs passaient grâce au paquet système). Ajouté au manifest et à `requirements.txt` | Fonction PDF annoncée cassée dans la 1.1.6 publiée |
| `afd00f3` | Vérification MAJ GitHub activée par défaut | Désormais opt-in : aucun appel réseau au démarrage par défaut (testé : 0 connexion) |
| (sidebar) | GNOME 51 (GTK 4.24, rendu Vulkan/GL) : replier/déplier un groupe de la barre latérale laissait des **pointillés verticaux** (restes des glyphes des titres) entre « Fichier » et « Studio ». Le layout est correct (rendu complet propre, `GSK_DEBUG=full-redraw` propre) : c'est le redraw partiel du GPU qui saute les lignes transparentes. Correctif CSS dans `ui_kit/theme.py` `_css_for_merged` (fond quasi invisible sur les en-têtes / lignes au repos) + test. **`ui_kit/theme.py` est identique dans Hub Dev, Réseau, Sécurité et Système (`ui/nav.py` aussi même schéma)** : même correctif à reporter | Artefacts visuels dans toute la barre latérale |
| `62aea62`, `b042c21`, `12db351` | Fichiers légaux, README anglais | Voir §6 |
| `d0b999d`, `bc1a13e` | Tests ajoutés : `tests/test_audit_critical.py` (mots de passe, hash, lots, renommage, construction de chaque page, dialogue MAJ) + `tests/conftest.py` | 4 des nouveaux tests échouent sur `main`, tous passent ici |

## 3. Reste à décider (produit / sécurité) — non modifié

1. **`--talk-name=org.freedesktop.Flatpak` (sandbox escape).** Cette permission permet à l'app de lancer n'importe quelle commande sur l'hôte (`flatpak-spawn --host`). Usages réels : lecture QR via `zbarimg` de l'hôte (Atelier), `flatpak info` (page Fichier), `host.which`. Le code d'ouverture de terminal pour les MAJ (`open_terminal_script`) n'est appelé nulle part. Recommandation : retirer la permission et embarquer un décodeur QR (ex. `zbar` en module Flatpak) ou retirer « Lire QR » du Flatpak. C'est la seule permission qui casse le modèle « 100 % local, isolé ».
2. ~~Runtime GNOME 49 → 51~~ → **fait** (décision utilisateur) : manifest en `runtime-version: "51"` (Python 3.14, GTK 4.24, libadwaita 1.10). Testé dans le bac à sable : 137/137 tests, 10 pages, Fichier, Renommer (+ annuler), Préférences, 0 connexion réseau. Les utilisateurs devront télécharger le runtime 51 à la prochaine installation.
3. ~~Vérification MAJ GitHub activée par défaut~~ → **fait** (`afd00f3`, décision utilisateur) : désactivée par défaut, opt-in dans Préférences. Les prefs sans la clé sont lues comme « off » ; un opt-in explicite est conservé. Note : les installations ≤ 1.1.6 ont enregistré `"auto_update_on_startup": true` dans leur `settings.json` (le code écrivait tous les défauts), elles garderont donc la vérif active jusqu'à ce que l'utilisateur la décoche.
4. **`--filesystem=home`** : nécessaire pour un outil fichiers ; `xdg-config/hub-utilitaires:create` et `xdg-data/hub-utilitaires:create` sont redondants avec `home` (servent seulement à la migration et au `launch.log`).

## 4. Points techniques restants (non bloquants)

- **Build Flatpak non reproductible** : modules Pillow/pypdf/PyYAML/segno installés par `pip` avec `--share=network` au moment du build, sans hash ni version figée. Refusé par Flathub ; à remplacer par des sources `type: file` + sha256 (ex. `flatpak-pip-generator`).
- **Source `type: dir path: ../..`** : tout le dépôt (dont `dist/`, `.git`) est copié dans le build. Ajouter `skip:` pour `dist`, `.git`, `.flatpak-builder`.
- **Code mort de mise à jour automatique** : `apply_update`, `install_bundle`, `install_flatpak_bundle`, `install_native_tarball`, `open_terminal_script` (`core/update_install.py`, réexportés par `core/updater.py`) ne sont appelés par aucune page. Ils contredisent « pas d'installation automatique » : à supprimer.
- **`hashutil.verify_manifest`** accepte des chemins absolus ou `../` dans un fichier SHA256SUMS : il ne fait que lire et hasher (aucune écriture), mais un manifeste externe peut faire lire n'importe quel fichier accessible. Restreindre à la racine.
- **`hashutil.parse_manifest_line`** : un nom de fichier qui commence par une espace perd cette espace.
- **`fileutil.extract_archive`** : protégé contre le zip-slip, mais écrase sans demander les fichiers existants et charge chaque membre entièrement en mémoire (bombe de décompression possible).
- **`generate.password(ensure_classes=True)`** : l'entropie affichée est légèrement surestimée (calcul sur l'alphabet complet).
- **`requirements.txt`** : `Pillow<13` alors que Pillow 13 existe (conflit avec d'autres paquets système sur CachyOS).
- **Lint** (`ruff --select F,B`) : imports inutilisés, `zip()` sans `strict=`, variable `done` inutilisée dans `tests/test_kit.py`.
- **metainfo** : `developer_name` obsolète → `<developer id=…><name>…</name></developer>` (avertissement `appstreamcli`).
- **Icônes manquantes dans le Flatpak** : dans le bac à sable, certaines icônes symboliques (sidebar « Carte » `drive-multiple-symbolic`, « Hash » `encryption-symbolic`, boutons d'en-tête) s'affichent en carré vide. Elles viennent du thème de l'hôte en natif et sont absentes du runtime. Embarquer les SVG ou choisir des icônes Adwaita présentes.
- **PyGIWarning** dans les tests : `ui/compat.py` importe `Adw` sans `gi.require_version('Adw', '1')`.
- Historique git : un commit a pour auteur une adresse `@pm.me` (les autres utilisent `noreply`). Information seulement, pas une fuite de secret.

## 5. Chemins de release non-Flatpak (décision : Flatpak uniquement) — signalés, non développés

- `Makefile` cible `dist` → `MrAurevoX_Kit-<version>.tar.gz` (+ `MANIFEST`, qui oublie d'ailleurs `INSTALLER-RACCOURCI-FLATPAK.sh`).
- `packaging/publish-to-linux-releases.sh` et `packaging/public-readme-native.md.in` : publication du tarball sur `Mr-Aurevo-X/linux-releases`, **dépôt qui n'existe plus** (`gh repo view` : introuvable).
- `core/update_url.py` / `update_fetch.py` : canal `native` (`NATIVE_RELEASES_API`, `NATIVE_DIRECT`, `install_native_tarball`) vers ce même dépôt inexistant. `update_channel()` renvoie toujours `flatpak`, donc c'est du code mort.
- `packaging/COMPAT.md` décrit encore une ligne « Natif — linux-releases ».
- `install.sh` / `uninstall.sh` / `LANCER.sh` : installation native depuis les sources (dev local, autorisé).

## 6. Licence et fichiers légaux (alignés sur l'app Windows `Hub-Utilitaires`)

- Ajoutés, adaptés à Linux : `NOTICE`, `PRIVACY.md`, `SECURITY.md`, `TERMS.md`, `THIRD_PARTY_NOTICES.md`, `TRADEMARK.md`. `LICENSE` était déjà identique au texte GPL-3.0 de la référence. Ces fichiers sont copiés dans le Flatpak et dans l'install native.
- `LICENSE.fr.md` **n'existe pas** dans le dépôt Windows de référence (HTTP 404) : pas créé. Une traduction française de la GPL n'a de toute façon aucune valeur juridique (la FSF n'en approuve aucune).
- En-têtes SPDX : les 78 fichiers `.py`/`.sh` sont déjà en `GPL-3.0-or-later` ; metainfo `project_license` = `GPL-3.0-or-later` ; aucune mention PolyForm ou « tous droits réservés » restante (LEGAL.md renvoie maintenant à TRADEMARK.md).
- Le dépôt est sous GPL depuis le tout premier commit (v1.0.0) : pas de clause « anciennes versions sous PolyForm » comme sur Windows.
- README réécrit en anglais avec la structure du README Windows (badges release / licence / « Linux (Flatpak) », capture `docs/screenshots/ui.png`). LEGAL.md reste bilingue FR/EN (affiché dans l'app).

### Réglages GitHub à faire (non modifiés, consigne)

- **Topic `polyform-noncommercial`** sur `Hub-Utilitaires-Linux` : faux, le code est GPL-3.0-or-later depuis v1.0.0. À retirer.
- **Signalement privé de vulnérabilités désactivé** (`private-vulnerability-reporting: false`) alors que `SECURITY.md` envoie vers `security/advisories/new` (il est activé sur le dépôt Windows). À activer : Settings → Code security → Private vulnerability reporting.
- Description du dépôt : « No account, no telemetry » reste vrai ; elle peut ajouter « update check opt-in ».

## 7. Cohérence

| Élément | Valeur |
| --- | --- |
| `VERSION` | 1.1.6 |
| README (FR/EN, liens de téléchargement) | 1.1.6 |
| metainfo `<release>` | 1.1.6 (2026-09-20) |
| Release GitHub `Hub-Utilitaires-Linux` | `v1.1.6` Latest, assets `.flatpak` + `INSTALLER-RACCOURCI-FLATPAK.sh` + `LEGAL.md` |
| `Mr-Aurevo-X/linux-flatpak-releases` (lecture seule) | **Aucune** release Hub Utilitaires. Seulement l'ancien « MrAurevoX Kit » (`org.mraurevox.MrAurevoXKit`, 2.1.0, autre app-id) ; son README renvoie encore à `linux-releases` (inexistant). `packaging/publish-to-linux-flatpak-releases.sh` vise ce dépôt avec un tag `Hub-Utilitaires-v*` jamais publié. À trancher : canal officiel = releases du dépôt source (ce que fait le README), ou bien `linux-flatpak-releases`. |
| Licence | GPL-3.0-or-later partout (LICENSE texte complet, COPYRIGHT, metainfo, SPDX, GitHub « GPL-3.0 ») |
| Description GitHub | Conforme aux fonctions vérifiées (« No account, no telemetry » : vrai, la seule connexion est la vérif MAJ annoncée) |
