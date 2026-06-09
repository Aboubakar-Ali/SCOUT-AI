# SCOUT AI — Détection d'attaquants sous-évalués

Dashboard interactif de scouting footballistique pour identifier les attaquants de 18-23 ans sous-évalués dans les 5 grands championnats européens (saison 2024-25).

**Cible :** Directeurs sportifs de clubs acheteurs-revendeurs  
**Données :** FBref (StatsBomb) × Transfermarkt — 164 joueurs analysés

---

## Aperçu

![Top Opportunités](exports/03_top15_opportunities.png)

---

## Fonctionnalités du dashboard

- **Carte Europe** — géolocalisation des opportunités par club, bulles proportionnelles à l'opportunity score
- **Performance / Valeur** — scatter plot avec courbe de valeur attendue (modèle RF)
- **Top Opportunités** — classement filtrable avec indice de sous-évaluation
- **Radars** — profil percentile de chaque joueur vs ses pairs
- **Tableau détail** — export filtrable par ligue, catégorie, âge, budget

---

## Système de scoring

### 1. Score de performance (0–100)
| Métrique | Poids |
|----------|-------|
| xG / 90 min | 30% |
| Buts / 90 min | 25% |
| Passes décisives / 90 min | 15% |
| Tirs cadrés / 90 min | 15% |
| Tirs / 90 min | 15% |

### 2. Valeur attendue
Random Forest Regressor (200 arbres) entraîné sur `performance_score`, `age`, `minutes` → prédiction de `log(market_value)`.

```
undervaluation_index = valeur_attendue / valeur_actuelle
```

### 3. Opportunity Score (0–100)
```
Opportunity = Performance × 40% + Sous-évaluation normalisée × 35% + Jeunesse × 25%
```

### 4. Catégories
| Catégorie | Critère |
|-----------|---------|
| Pépite | Sous-évaluation ≥ 1.5× ET top 25% Opportunity Score |
| Opportunité | Sous-évaluation ≥ 1.0× ET Opportunity Score > médiane |
| Surcôté | Sous-évaluation < 0.8 |
| À surveiller | Autres |

---

## Stack technique

| Étape | Outils |
|-------|--------|
| Collecte | `soccerdata` (FBref), `requests` + `BeautifulSoup` (Transfermarkt) |
| Traitement | `pandas`, `numpy`, `difflib` (jointure floue) |
| Modélisation | `scikit-learn` (MinMaxScaler, RandomForestRegressor) |
| Visualisation | `plotly`, `matplotlib`, `seaborn` |
| Dashboard | `Dash 2.14.2`, `dash-bootstrap-components` (thème CYBORG) |

---

## Lancer le dashboard

```bash
# Installer les dépendances
pip install dash==2.14.2 dash-bootstrap-components plotly pandas scikit-learn

# Lancer
python app.py
```

Ouvrir **http://127.0.0.1:8050**

---

## Structure du projet

```
├── app.py                  # Dashboard Dash (dark theme)
├── build_scoring.py        # Pipeline EDA + scoring + exports PNG
├── build_map.py            # Carte Europe interactive (Plotly)
├── collect_data.py         # Collecte FBref + Transfermarkt
├── exports/
│   ├── attackers_scored.csv        # Dataset final (164 joueurs)
│   ├── 07_europe_map_radar.html    # Carte interactive standalone
│   └── *.png                       # Visualisations statiques
├── data/processed/
│   └── attackers_final.csv
└── notebooks/
    ├── 01_data_collection.ipynb
    └── 02_eda_scoring.ipynb
```

---

## Filtres appliqués

- Poste : attaquant (FW)
- Âge : 18–23 ans
- Temps de jeu minimum : 450 minutes
- Championnats : Premier League, La Liga, Bundesliga, Serie A, Ligue 1
