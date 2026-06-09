# Note Méthodologique : Analyse Exploratoire
**Projet : Scout AI — Détection d'attaquants sous-évalués**  
**Saison 2024-25 | Top 5 ligues européennes**

---

## Problème choisi

**Client :** Un directeur sportif de club de football à vocation acheteur-revendeur (modèle type Rennes, Brighton, Bayer Leverkusen) dont la stratégie repose sur l'acquisition de talents à fort potentiel à prix contenu, leur développement, puis leur revente avec une plus-value significative.

**Problématique évoquée :** Face à l'explosion des valeurs marchandes et à la concurrence accrue sur le marché des transferts, comment identifier efficacement — parmi les centaines d'attaquants actifs dans les grands championnats — ceux qui sont statistiquement sous-évalués par rapport à leurs performances réelles ?

**Problème identifié :** Il n'existe pas d'outil consolidé croisant données de performance avancées et valeurs marchandes pour produire un score d'opportunité exploitable. Les scouts s'appuient encore largement sur l'observation terrain et des données parcellaires, ce qui génère des angles morts et des inefficiences de marché exploitables.

**Périmètre retenu :** Attaquants (FW) âgés de 18 à 23 ans, ayant joué au minimum 450 minutes, dans les 5 ligues majeures (Premier League, La Liga, Bundesliga, Serie A, Ligue 1) sur la saison 2024-25.

---

## Dataset retenu

**Deux sources croisées :**

**1. FBref / StatsBomb** — via la librairie Python `soccerdata`  
Statistiques avancées par joueur et par saison : buts, passes décisives, expected goals (xG), tirs, tirs cadrés, temps de jeu. Données issues du partenariat FBref × StatsBomb, référence en matière d'analyse football.  
- 4 tables collectées : `standard`, `shooting`, `playing_time`, `misc`
- Pertinence : métriques par 90 minutes, indépendantes du temps de jeu, comparables entre ligues

**2. Transfermarkt** — scraping des pages club  
Valeurs marchandes officielles par joueur, exprimées en millions d'euros. Transfermarkt est la référence du marché des transferts, utilisée par les clubs professionnels comme base de négociation.  
- Scraping de 100 pages de squads (5 ligues × 20 clubs)
- 3 788 joueurs collectés

**Jointure :** correspondance exacte sur le nom normalisé (suppression des accents, lowercase), complétée par une jointure floue (`difflib.get_close_matches`, seuil 0.82) pour les variantes orthographiques. Taux de correspondance : **95,3 %**.

**Dataset final :** 164 joueurs après application des filtres (poste FW, 18-23 ans, ≥ 450 min, valeur TM disponible).

---

## Technologies utilisées

| Étape | Outil | Usage |
|-------|-------|-------|
| Collecte FBref | `soccerdata 1.9.0` | API wrapper FBref, téléchargement des stats par saison |
| Collecte Transfermarkt | `requests` + `BeautifulSoup` | Scraping HTML des pages squad par club |
| Traitement | `pandas`, `numpy` | Fusion des tables, calcul des métriques per 90, nettoyage |
| Jointure floue | `difflib` | Correspondance noms FBref ↔ Transfermarkt |
| Normalisation | `scikit-learn MinMaxScaler` | Mise à l'échelle 0-100 des métriques |
| Modélisation | `scikit-learn RandomForestRegressor` | Estimation de la valeur marchande attendue |
| Visualisations statiques | `matplotlib`, `seaborn` | Export PNG (EDA, distributions, radars) |
| Visualisations interactives | `plotly` | Carte Europe, scatter, radars, bar charts |
| Dashboard | `Dash 2.14.2` + `dash-bootstrap-components` | Application web interactive (thème dark CYBORG) |

**Langage :** Python 3.11  
**Environnement :** Anaconda, Windows 11

---

## Hypothèses et tests

**H1 — Les métriques per 90 minutes sont plus discriminantes que les totaux absolus**  
*Justification :* Un attaquant remplaçant jouant 500 minutes peut avoir moins de buts au total qu'un titulaire indiscutable, mais un ratio buts/90 supérieur. En normalisant par le temps de jeu, on compare des profils à intensité équivalente.  
*Validation :* Le filtre à 450 minutes minimum garantit une taille d'échantillon suffisante (≥ 5 matchs complets) pour que les ratios per 90 soient statistiquement significatifs.

**H2 — Il existe une relation systématique entre performance statistique et valeur marchande**  
*Test :* Entraînement d'un Random Forest Regressor (200 arbres) sur `performance_score`, `âge`, `minutes` → prédiction de `log(market_value)`. Le modèle capture la structure centrale du marché. Les joueurs s'écartant significativement de cette tendance (valeur réelle < valeur prédite) sont considérés comme anomalies de valorisation.  
*Résultat :* L'indice de sous-évaluation moyen du dataset est de **1,10**, confirmant que le marché présente des inefficiences exploitables, particulièrement sur les jeunes joueurs de Ligue 1 et Serie A.

**H3 — La jeunesse amplifie la valeur d'une opportunité de recrutement**  
*Justification :* Un attaquant de 18 ans performant autant qu'un joueur de 23 ans a une espérance de progression et de valeur de revente structurellement supérieure. Le score de jeunesse (inversement proportionnel à l'âge, normalisé 0-100) est pondéré à 25% dans l'opportunity score.

**H4 — La Ligue 1 et la Serie A présentent plus d'inefficiences de marché**  
*Observation :* Sur les 16 joueurs classés "Pépite", 5 viennent de Ligue 1 (31%) et la Ligue 1 représente le plus grand nombre de joueurs analysés (46/164, soit 28%). La sous-exposition médiatique de ces ligues par rapport à la Premier League crée des angles morts dans l'évaluation du marché.

---

## Synthèse des résultats

**164 attaquants** analysés, répartis en 4 catégories :

| Catégorie | Nombre | Critère |
|-----------|--------|---------|
| **Pépite** | 16 (10%) | Sous-évaluation ≥ 1,5× ET top 25% Opportunity Score |
| **Opportunité** | 36 (22%) | Sous-évaluation ≥ 1,0× ET Opportunity Score > médiane |
| **À surveiller** | 74 (45%) | Profil intermédiaire |
| **Surcôté** | 38 (23%) | Valeur marchande > valeur attendue par le modèle |

**Top 5 opportunités identifiées :**

| Joueur | Club | Âge | Valeur TM | Valeur estimée | Indice sous-éval. | Score |
|--------|------|-----|-----------|----------------|-------------------|-------|
| Nicolás Paz | Como (ITA) | 19 ans | 0,7 M€ | 3,3 M€ | **×4,7** | 72,3 |
| Abdoul Ouattara | Strasbourg (FRA) | 18 ans | 1,2 M€ | 2,3 M€ | ×1,9 | 67,2 |
| Williot Swedberg | Celta Vigo (ESP) | 20 ans | 5,0 M€ | 9,9 M€ | ×2,0 | 64,8 |
| Badredine Bouanani | Nice (FRA) | 19 ans | 7,0 M€ | 10,6 M€ | ×1,5 | 60,3 |
| Mamadou Diakhon | Reims (FRA) | 18 ans | 3,0 M€ | 4,5 M€ | ×1,5 | 59,3 |

**Représentation graphique :** voir `exports/03_top15_opportunities.png` et le dashboard interactif (`app.py`).

---

## Formulation auprès du client

En tant que directeur sportif, voici comment utiliser les résultats de cet outil :

**L'Opportunity Score** est votre boussole principale. Un score > 60 sur 100 signale un joueur qui performe au-dessus de ce que son prix actuel laisse supposer. Plus le score est élevé, plus la fenêtre d'opportunité est large avant que le marché ne corrige cette anomalie.

**L'indice de sous-évaluation** vous dit combien vous payez par rapport à ce que le joueur "devrait" coûter statistiquement. Un indice de 4,7 pour Nicolás Paz signifie que son prix actuel (0,7 M€) est 4,7 fois inférieur à ce que ses performances justifieraient — c'est le type de déséquilibre que les clubs acheteurs-revendeurs cherchent.

**Les catégories en pratique :**
- **Pépite** → action immédiate recommandée, risque de correction rapide du marché
- **Opportunité** → à surveiller sur 1-2 fenêtres de transferts
- **À surveiller** → intégrer dans la watchlist longue durée
- **Surcôté** → à éviter ou à négocier agressivement à la baisse

**Recommandation prioritaire :** concentrer les efforts de négociation sur les 16 Pépites identifiées, en ciblant en priorité les joueurs issus de ligues moins médiatisées (Ligue 1, Serie A) où la pression concurrentielle est moindre.

---

## Limites et améliorations possibles

**Limites actuelles :**

1. **Modèle entraîné sur le même dataset** : le Random Forest prédit la valeur attendue sur les 164 joueurs sans séparation train/test rigoureuse. Il capture la structure interne des données plutôt qu'une vraie généralisation. Pour un usage en production, une validation croisée sur données multi-saisons serait nécessaire.

2. **Absence de métriques défensives et de pressing** : le scoring ne prend en compte que les contributions offensives. Des métriques comme les pressing réussis, les duels gagnés ou la progression balle au pied enrichiraient le profil.

3. **Valeurs marchandes statiques** : Transfermarkt met à jour ses valeurs ponctuellement. Une lecture en milieu de saison peut ne pas refléter les performances récentes (blessure, forme du moment).

4. **Pas de contexte tactique** : un attaquant dans un système très défensif performera mécaniquement moins bien qu'un joueur évoluant dans un pressing haut — le score de performance ne neutralise pas complètement l'effet système.

5. **Périmètre restreint aux 5 grandes ligues** : des opportunités existent dans les ligues secondaires (Eredivisie, Liga Portugal, Jupiler Pro League) qui servent historiquement de tremplin.

**Améliorations envisageables :**

- Intégrer des données de progression physique (accélération, distance parcourue) via tracking GPS
- Élargir à d'autres ligues européennes (niveaux 2 des grands championnats inclus)
- Ajouter une dimension temporelle : évolution du score saison par saison pour détecter les joueurs en montée de forme
- Connecter une API Transfermarkt officielle pour des valeurs en temps réel
- Intégrer un modèle de projection à 3 ans basé sur des trajectoires historiques de joueurs similaires (similarity scores)
