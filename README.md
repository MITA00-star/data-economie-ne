# Data Économie NE

Site de tableaux de bord sur l’économie du Niger, construit à partir de deux publications officielles de l’INS :
les *Comptes économiques de la Nation* (décembre 2025) et l’*Annuaire statistique 2020-2024*.

Technologies : HTML, CSS et JavaScript (sans framework), Chart.js pour les graphiques, SVG pour le logo et l’illustration.
Aucun serveur ni base de données : les données sont dans `data/tables.js`.

## Ouvrir dans VS Code

1. VS Code → **Fichier → Ouvrir le dossier…** → choisir ce dossier.
2. Installer l’extension **Live Server** (VS Code la propose automatiquement).
3. Clic droit sur `index.html` → **Open with Live Server**.

Le site fonctionne aussi en double-cliquant sur `index.html` (aucune connexion nécessaire : Chart.js est dans `vendor/`).

## Structure

| Fichier ou dossier | Rôle |
|---|---|
| `index.html` | Page unique ; la navigation se fait avec `#vue`, `#prod`, `#dem`, etc. |
| `css/style.css` | Design : couleurs (variables en haut du fichier), mode clair et sombre, version téléphone |
| `js/app.js` | Application : pages, graphiques (liste `def("clé", …)`), onglets Tableau / Sources / Télécharger, explorateur, page L’auteur |
| `data/tables.js` | Les 23 tableaux de l’INS utilisés par le site |
| `data/tables.json` | Les mêmes données en JSON |
| `assets/` | Logo (SVG et PNG) et photo de l’auteur |
| `vendor/chart.umd.js` | Chart.js 4.4.1 (licence MIT) |
| `scripts/` | Extraction des tableaux depuis les PDF de l’INS |

## Modifier le site

- **Ajouter un graphique** : dans `js/app.js`, copier un bloc `def("clé", titre, sous-titre, [tableaux sources], note, fonction)`, puis ajouter `"clé"` dans la liste `PAGES` de la page voulue.
- **Changer les couleurs** : variables CSS `--bl` (vert), `--ac` (orange), `--sb` (menu) dans `css/style.css`.
- **Page L’auteur** : fonction `aut()` dans `js/app.js`. Les liens de contact ne sont pas encore renseignés.

## Mettre à jour les données

1. Placer les PDF de l’INS dans `pdf/` (noms : `annuaire_statistique_ins_2020_2024_vf.pdf` et `cna_definitifs_2022_revises_2016_2021_VF.pdf`).
2. Installer poppler (commande `pdftotext`) et Python 3.
3. Lancer `python scripts/extract_tables.py`.

Le script relit les tableaux, applique les mêmes règles et réécrit `data/tables.js` et `data/tables.json`.
Pour une nouvelle édition de l’annuaire, les numéros de pages dans `scripts/extract_tables.py` seront à adapter.

## Mettre en ligne (Cloudflare Pages)

1. Envoyer le dossier sur GitHub.
2. Cloudflare Pages → **Create a project** → connecter le dépôt.
3. Commande de build : aucune. Dossier de sortie : `/` (la racine).

## Précautions

- Les chiffres 2023 et 2024 sont provisoires et viennent de l’ancienne série ; la série révisée s’arrête en 2022 (page « Qualité et méthode »).
- Ce site n’est pas une publication de l’INS et n’a pas été validé par lui. Vérifiez les conditions de réutilisation de ses données avant une diffusion large.
