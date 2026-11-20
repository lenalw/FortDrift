Jeu de course 2D réalisé en Python avec Pygame

## Prérequis

- Python 3.10 ou plus récent
- Un terminal et un environnement graphique

## Installation et lancement

Depuis la racine du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python main.py
```

Sur Windows (PowerShell), remplacer `source .venv/bin/activate` par `.venv\Scripts\Activate.ps1` et `cp .env.example .env` par `Copy-Item .env.example .env`.

## Configuration

La fenêtre peut être configurée dans `.env` :

```env
WINDOW_WIDTH=1024
WINDOW_HEIGHT=768
FPS=60
```

Le fichier `.env` est ignoré par Git grâce à `.gitignore`. Ne pas y placer de secrets destinés au dépôt.

## Tests

```bash
python -m unittest discover -s tests -v
```

# Note on IA usage

circuits/test_track.txt was generated with AI, only to avoid typing the grid letter by letter
