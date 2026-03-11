# Badminton Vision

Projet d’analyse de jeu de badminton à partir de vidéos : détection du volant et des joueurs, suivi des trajectoires, détection des frappes et des rallyes, statistiques et visualisations.

## Objectifs

- **Principal** : analyse de jeu (rallyes, zones, types de coups, statistiques).
- **Bonus** : trajectoires 2D/3D, heatmaps, timeline, export de rapports.

## Prérequis

- Python 3.12+
- Dépendances : voir `requirements.txt`

## Installation

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
# ou: venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## Structure du projet

- `src/` — code source (ingestion, détection, tracking, events, analysis, visualization, export)
- `scripts/` — scripts CLI (`run_pipeline.py`, etc.)
- `config/` — configuration (YAML)
- `data/` — vidéos et sorties (voir `data/README.md`)
- `notebooks/` — expérimentations Jupyter
- `tests/` — tests
- `docs/` — documentation

## Commandes de base

### Infos vidéo (module d’ingestion)

```bash
python scripts/video_info.py data/videos/ma_video.mp4
```

### Pipeline complet (Phase 1 + Phase 2)

```bash
python scripts/run_pipeline.py data/videos/ma_video.mp4 --output data/outputs/
```

Génère :
- **Trajectoire** : `{nom}_trajectory.json` (points 2D du volant)
- **Vidéo annotée** : `{nom}_annotated.mp4` (trajectoire dessinée ; désactiver avec `--no-video`)
- **Analyse de jeu** : `{nom}_game_analysis.json` (rallyes, frappes, zones, types de coups, statistiques)

## Configuration

Copier ou adapter `config/default.yaml` pour les chemins et seuils (détection, tracking, etc.).

## Licence

Projet personnel — à définir.
