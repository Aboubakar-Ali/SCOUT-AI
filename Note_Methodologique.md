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

Quatre hypothèses statistiques ont été formulées et testées sur le dataset final (n = 164 joueurs).

---

### H1 — La performance statistique est corrélée positivement à la valeur marchande

**H₀ :** Il n'existe pas de relation linéaire entre le score de performance et la valeur marchande (ρ = 0).  
**H₁ :** Il existe une corrélation positive et significative entre les deux variables.

**Tests réalisés :**
- **Corrélation de Pearson** (relation linéaire) : r = **0,529**, p < 0,0001
- **Corrélation de Spearman** (relation monotone, robuste aux outliers) : ρ = **0,577**, p < 0,0001

**Résultat :** H₀ rejetée. La corrélation est modérée-forte et hautement significative (α = 0,05). Le marché intègre bien la performance dans les valorisations, mais l'écart entre r et ρ (0,529 vs 0,577) indique la présence de valeurs extrêmes qui tirent la relation linéaire vers le bas — c'est précisément là que se trouvent les anomalies exploitables.

---

### H2 — La valeur marchande ne suit pas une distribution normale, justifiant une transformation logarithmique

**H₀ :** La variable `market_value_m` suit une loi normale.  
**H₁ :** Elle ne suit pas une loi normale.

**Test réalisé :** Test de Shapiro-Wilk (adapté aux petits échantillons, n < 200)

| Variable | W | p-value | Conclusion |
|----------|---|---------|------------|
| `market_value_m` brute | 0,777 | < 0,0001 | **Non normale** — forte asymétrie droite |
| `log(market_value_m + 1)` | 0,983 | 0,045 | Quasi-normale (p > 0,01) |

**Résultat :** H₀ rejetée pour la variable brute. La transformation log normalise suffisamment la distribution pour justifier son utilisation comme variable cible dans le Random Forest. C'est pourquoi le modèle prédit `log(valeur)` puis retransforme avec `exp()`.

---

### H3 — L'opportunity score varie significativement selon la ligue d'appartenance

**H₀ :** L'opportunity score médian est identique dans toutes les ligues.  
**H₁ :** Il existe au moins une ligue dont la distribution de l'opportunity score est significativement différente.

**Test réalisé :** Test de Kruskal-Wallis (alternative non-paramétrique à l'ANOVA, sans hypothèse de normalité)

**Résultat :** H = **21,0**, p = **0,0003** → H₀ rejetée.

| Ligue | Moyenne | Médiane |
|-------|---------|---------|
| **Ligue 1** | **39,3** | **39,9** |
| Bundesliga | 35,9 | 34,5 |
| Serie A | 31,0 | 28,0 |
| La Liga | 32,3 | 31,4 |
| Premier League | 27,9 | 29,7 |

**Interprétation :** La Ligue 1 présente les opportunités de recrutement les plus élevées en médiane. La Premier League affiche les scores les plus faibles, cohérent avec un marché surévalué par son exposition médiatique. Ce résultat valide statistiquement l'hypothèse d'inefficiences de marché différenciées selon les ligues.

---

### H4 — Les joueurs classés "Pépite" ne se distinguent pas des autres par leur performance brute, mais par leur sous-évaluation

**H₀ :** Le score de performance médian des Pépites est identique à celui des autres joueurs.  
**H₁ :** Il existe une différence significative de performance entre les deux groupes.

**Test réalisé :** Test de Mann-Whitney U (comparaison de deux groupes indépendants, non-paramétrique)

**Résultat :** U = 1 283, p = **0,585** → H₀ **non rejetée**.

Médiane performance score : Pépites = **30,8** vs autres = **27,2** — différence non significative.

**Interprétation :** Ce résultat est contre-intuitif mais fondamental : une Pépite n'est pas nécessairement un joueur plus performant que la moyenne. C'est un joueur dont la valeur marchande est anormalement basse par rapport à ses performances. Le marché a raté quelque chose sur lui — c'est l'inefficience que notre modèle détecte. Un directeur sportif qui chercherait uniquement les meilleurs performers passerait à côté des meilleures opportunités financières.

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
