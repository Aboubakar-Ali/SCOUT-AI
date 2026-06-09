# -*- coding: utf-8 -*-
"""
EDA, scoring et export visualisations
Attaquants sous-evalues - Top 5 ligues - 18-23 ans
"""
import re
import sys
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
from difflib import get_close_matches

sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings('ignore')
plt.rcParams['figure.dpi'] = 130
sns.set_theme(style='whitegrid', palette='muted')

DATA_RAW  = 'data/raw'
DATA_PROC = 'data/processed'
EXPORTS   = 'exports'
for d in [DATA_PROC, EXPORTS]:
    os.makedirs(d, exist_ok=True)

# ── 1. Chargement FBref ──────────────────────────────────────────────────────

print('Chargement FBref...')

def load_fbref(fname):
    df = pd.read_csv(os.path.join(DATA_RAW, fname), header=[0,1], index_col=[0,1,2,3])
    df.columns = ['_'.join(c).strip('_') for c in df.columns]
    return df.reset_index()

std  = load_fbref('fbref_standard.csv')
shot = load_fbref('fbref_shooting.csv')
misc = load_fbref('fbref_misc.csv')
pt   = load_fbref('fbref_playing_time.csv')

# Colonnes cles
KEY = ['league', 'season', 'team', 'player']

fbref = std.merge(shot, on=KEY, how='left', suffixes=('', '_sh'))
fbref = fbref.merge(misc, on=KEY, how='left', suffixes=('', '_mc'))
fbref = fbref.merge(pt,   on=KEY, how='left', suffixes=('', '_pt'))

print(f'  FBref fusionne: {fbref.shape}')

# Noms de colonnes utiles
def col(df, *kw):
    """Premiere colonne contenant tous les mots-cles (insensible casse)."""
    for c in df.columns:
        if all(k.lower() in c.lower() for k in kw):
            return c
    return None

COL_POS  = col(fbref, 'pos')
COL_AGE  = col(fbref, 'age')
COL_BORN = col(fbref, 'born')
COL_MIN  = col(fbref, 'playing time', 'min') or col(fbref, 'min')
COL_90S  = col(fbref, 'playing time', '90') or col(fbref, '90s')

print(f'  pos={COL_POS} age={COL_AGE} min={COL_MIN} 90s={COL_90S}')

# ── 2. Filtre attaquants 18-23 ans, min 450 min ──────────────────────────────

fbref[COL_AGE]  = pd.to_numeric(fbref[COL_AGE],  errors='coerce')
fbref[COL_MIN]  = pd.to_numeric(fbref[COL_MIN],  errors='coerce')

mask = (
    fbref[COL_POS].str.contains('FW', na=False) &
    fbref[COL_AGE].between(18, 23) &
    (fbref[COL_MIN] >= 450)
)
att = fbref[mask].copy()
print(f'  Attaquants 18-23 (>=450 min): {len(att)}')

# ── 3. Metriques per 90 ──────────────────────────────────────────────────────

ninety = pd.to_numeric(att[COL_90S], errors='coerce').replace(0, np.nan)

def p90(col_name, already_p90=False):
    c = col(att, col_name) if isinstance(col_name, str) else col_name
    if c is None:
        return pd.Series(np.nan, index=att.index)
    s = pd.to_numeric(att[c], errors='coerce')
    return s if already_p90 else s / ninety

# Stats standard
gls_p90  = p90('performance_gls')
ast_p90  = p90('performance_ast')
gapk_p90 = p90('performance_g-pk')

# Stats shooting
xg_raw   = col(att, 'standard_xg') or col(att, 'xg')
npxg_raw = None  # pas disponible dans cette version FBref
sot_p90  = p90('standard_sot')
sh_p90   = p90('standard_sh')

xg_p90  = p90(xg_raw) if xg_raw else pd.Series(np.nan, index=att.index)

# Per 90 deja calcules dans standard
gls_per90_col = col(att, 'per 90 minutes_gls') or col(att, 'per90_gls')
ast_per90_col = col(att, 'per 90 minutes_ast') or col(att, 'per90_ast')

if gls_per90_col:
    gls_p90 = pd.to_numeric(att[gls_per90_col], errors='coerce')
if ast_per90_col:
    ast_p90 = pd.to_numeric(att[ast_per90_col], errors='coerce')

att = att.copy()
att['gls_p90']  = gls_p90.values
att['ast_p90']  = ast_p90.values
att['xg_p90']   = xg_p90.values
att['sot_p90']  = sot_p90.values
att['sh_p90']   = sh_p90.values
att['minutes']  = pd.to_numeric(att[COL_MIN], errors='coerce')
att['age']      = pd.to_numeric(att[COL_AGE], errors='coerce')

# ── 4. Score de performance (0-100) ─────────────────────────────────────────

METRICS = {
    'xg_p90':   0.30,
    'gls_p90':  0.25,
    'ast_p90':  0.15,
    'sot_p90':  0.15,
    'sh_p90':   0.15,
}
avail = {m: w for m, w in METRICS.items() if att[m].notna().sum() > 5}
total_w = sum(avail.values())

scaler = MinMaxScaler()
mat = att[list(avail.keys())].copy()
mat_filled = mat.fillna(mat.median())
mat_scaled = pd.DataFrame(scaler.fit_transform(mat_filled) * 100,
                           columns=list(avail.keys()), index=att.index)

att['performance_score'] = sum(
    mat_scaled[m] * w for m, w in avail.items()
) / total_w

print(f'  Performance score: moy={att["performance_score"].mean():.1f} std={att["performance_score"].std():.1f}')

# ── 5. Jointure Transfermarkt ────────────────────────────────────────────────

print('Jointure Transfermarkt...')

def clean(name):
    import unicodedata
    if pd.isna(name): return ''
    n = str(name).lower().strip()
    n = unicodedata.normalize('NFD', n)
    n = ''.join(c for c in n if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', n)

tm = pd.read_csv(os.path.join(DATA_RAW, 'transfermarkt_players.csv'))
tm['name_clean'] = tm['name'].apply(clean)
att['name_clean'] = att['player'].apply(clean)

# Jointure exacte
merged = att.merge(
    tm[['name_clean', 'market_value_m', 'nationality', 'position_tm']],
    on='name_clean', how='left'
)

# Fuzzy pour les non-matches
tm_names = tm['name_clean'].tolist()
tm_idx = tm.set_index('name_clean')[['market_value_m', 'nationality', 'position_tm']]

unmatched = merged[merged['market_value_m'].isna()]['name_clean'].unique()
for nm in unmatched:
    matches = get_close_matches(nm, tm_names, n=1, cutoff=0.82)
    if matches:
        row = tm_idx.loc[matches[0]]
        # Handle duplicate index entries by taking the first
        if isinstance(row, pd.DataFrame):
            row = row.iloc[0]
        mv = row['market_value_m']
        merged.loc[merged['name_clean'] == nm, 'market_value_m'] = float(mv) if pd.notna(mv) else np.nan
        merged.loc[merged['name_clean'] == nm, 'nationality'] = row['nationality']

match_rate = merged['market_value_m'].notna().mean()
print(f'  Taux de match: {match_rate:.1%} ({merged["market_value_m"].notna().sum()}/{len(merged)})')

df = merged[merged['market_value_m'].notna()].drop_duplicates(subset=['player', 'team', 'league']).copy()
print(f'  Dataset final: {len(df)} joueurs avec valeur TM')

# ── 6. Indice de sous-evaluation ─────────────────────────────────────────────

print('Calcul scoring...')

X = df[['performance_score', 'age', 'minutes']].fillna(0).values
y = np.log1p(df['market_value_m'].values)

rf = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
rf.fit(X, y)

df['expected_value_m'] = np.expm1(rf.predict(X))
df['undervaluation_index'] = (df['expected_value_m'] / df['market_value_m']).clip(upper=10)

age_sc = MinMaxScaler()
df['age_score'] = 100 - age_sc.fit_transform(df[['age']]).flatten() * 100

ui_sc = MinMaxScaler()
df['ui_norm'] = ui_sc.fit_transform(
    df[['undervaluation_index']].clip(upper=df['undervaluation_index'].quantile(0.95))
).flatten() * 100

df['opportunity_score'] = (
    df['performance_score'] * 0.40 +
    df['ui_norm']           * 0.35 +
    df['age_score']         * 0.25
)

df['progression_score'] = df['performance_score'] * 0.6 + df['age_score'] * 0.4

top20 = df.nlargest(20, 'opportunity_score')[[
    'player', 'team', 'league', 'age', 'minutes',
    'market_value_m', 'expected_value_m',
    'undervaluation_index', 'performance_score', 'opportunity_score'
]]
print('\nTop 20 opportunites:')
print(top20.to_string(index=False))

# ── 7. Export CSV pour Tableau ───────────────────────────────────────────────

EXPORT_COLS = [
    'player', 'team', 'league', 'age', 'nationality', 'minutes',
    'gls_p90', 'ast_p90', 'xg_p90', 'sot_p90', 'sh_p90',
    'performance_score', 'market_value_m', 'expected_value_m',
    'undervaluation_index', 'progression_score', 'opportunity_score', 'age_score',
]
export_cols = [c for c in EXPORT_COLS if c in df.columns]
df_exp = df[export_cols].round(3).copy()

# Ligue courte
df_exp['league_short'] = df_exp['league'].str.split('-').str[-1]

# Categorie recrutement
conds = [
    (df_exp['undervaluation_index'] >= 1.5) & (df_exp['opportunity_score'] >= df_exp['opportunity_score'].quantile(0.75)),
    (df_exp['undervaluation_index'] >= 1.0) & (df_exp['opportunity_score'] >= df_exp['opportunity_score'].median()),
    (df_exp['undervaluation_index'] < 0.8),
]
cats = ['Pepite', 'Opportunite', 'Surcote']
df_exp['categorie'] = np.select(conds, cats, default='A surveiller')

df_exp.to_csv(os.path.join(EXPORTS,   'attackers_scored.csv'), index=False, encoding='utf-8-sig')
df_exp.to_csv(os.path.join(DATA_PROC, 'attackers_final.csv'),  index=False, encoding='utf-8-sig')

print(f'\nExport: {len(df_exp)} joueurs')
print(df_exp['categorie'].value_counts().to_string())

# ── 8. Visualisations ────────────────────────────────────────────────────────

print('\nGeneration des visuels...')

palette_ligue = {
    'Premier League': '#3d5a80',
    'La Liga':        '#e76f51',
    'Bundesliga':     '#2a9d8f',
    'Serie A':        '#023e8a',
    'Ligue 1':        '#e9c46a',
}
def ligue_color(ligue_full):
    for k, v in palette_ligue.items():
        if k.lower() in ligue_full.lower():
            return v
    return '#888888'

df_exp['color'] = df_exp['league'].apply(ligue_color)

# --- Fig 1: Distribution valeur marchande ---
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
df_exp['market_value_m'].hist(bins=35, ax=axes[0], color='steelblue', edgecolor='white')
axes[0].set_title('Distribution valeur marchande (EUR M)', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Valeur (M EUR)')
axes[0].set_ylabel('Nombre de joueurs')

np.log1p(df_exp['market_value_m']).hist(bins=35, ax=axes[1], color='darkorange', edgecolor='white')
axes[1].set_title('Distribution log(valeur marchande)', fontsize=12, fontweight='bold')
axes[1].set_xlabel('log(Valeur + 1)')
axes[1].set_ylabel('Nombre de joueurs')

plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '01_market_value_distribution.png'), bbox_inches='tight')
plt.close()
print('  01_market_value_distribution.png OK')

# --- Fig 2: Scatter performance vs valeur ---
fig, ax = plt.subplots(figsize=(12, 8))
for league, grp in df_exp.groupby('league_short'):
    c = ligue_color(league)
    ax.scatter(grp['performance_score'], grp['market_value_m'],
               alpha=0.6, s=grp['minutes']/25, color=c, label=league, edgecolors='white', linewidth=0.4)

# Courbe expected value
df_sorted = df[['performance_score', 'expected_value_m']].sort_values('performance_score')
ax.plot(df_sorted['performance_score'], df_sorted['expected_value_m'],
        '--', color='black', linewidth=1.5, label='Valeur estimee (modele)', zorder=5)

# Annotations top 10
top10 = df.nlargest(10, 'opportunity_score')
for _, row in top10.iterrows():
    ax.annotate(row['player'].split()[-1],
                (row['performance_score'], row['market_value_m']),
                fontsize=7.5, ha='center', va='bottom',
                xytext=(0, 5), textcoords='offset points')

ax.set_xlabel('Score de performance (0-100)', fontsize=12)
ax.set_ylabel('Valeur marchande (M EUR)', fontsize=12)
ax.set_title('Performance vs Valeur marchande\nAttaquants 18-23 ans, Top 5 ligues 2024-25',
             fontsize=13, fontweight='bold')
ax.legend(fontsize=9, markerscale=1.5)
plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '02_scatter_perf_vs_value.png'), bbox_inches='tight')
plt.close()
print('  02_scatter_perf_vs_value.png OK')

# --- Fig 3: Top 15 barres ---
top15 = df_exp.nlargest(15, 'opportunity_score').sort_values('opportunity_score')
cmap = plt.cm.RdYlGn
norm = plt.Normalize(top15['undervaluation_index'].min(), top15['undervaluation_index'].max())
colors_bar = [cmap(norm(v)) for v in top15['undervaluation_index']]

fig, ax = plt.subplots(figsize=(12, 7))
labels = top15['player'] + ' | ' + top15['league_short'] + ' | ' + top15['age'].astype(str) + ' ans'
bars = ax.barh(labels, top15['opportunity_score'], color=colors_bar, edgecolor='white', height=0.65)

for bar, (_, row) in zip(bars, top15.iterrows()):
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
            f"EUR {row['market_value_m']:.1f}M  x{row['undervaluation_index']:.1f}",
            va='center', fontsize=8.5)

sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
plt.colorbar(sm, ax=ax, label='Indice sous-evaluation', shrink=0.7)
ax.set_xlabel('Opportunity Score (0-100)', fontsize=11)
ax.set_title('Top 15 opportunites de recrutement\n(perf 40% + sous-eval 35% + jeunesse 25%)',
             fontsize=12, fontweight='bold')
ax.set_xlim(0, 115)
plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '03_top15_opportunities.png'), bbox_inches='tight')
plt.close()
print('  03_top15_opportunities.png OK')

# --- Fig 4: Bubble chart sous-evaluation vs progression ---
fig, ax = plt.subplots(figsize=(13, 8))
sc = ax.scatter(
    df_exp['undervaluation_index'],
    df_exp['progression_score'],
    s=df_exp['minutes'] / 20,
    c=df_exp['opportunity_score'],
    cmap='RdYlGn',
    alpha=0.7, edgecolors='white', linewidth=0.4
)
plt.colorbar(sc, ax=ax, label='Opportunity Score')

ax.axvline(1.0, linestyle='--', color='gray', linewidth=1, alpha=0.7)
ax.axhline(df_exp['progression_score'].median(), linestyle=':', color='gray', linewidth=1, alpha=0.7)
ax.text(1.02, ax.get_ylim()[0] + 1, 'Valeur juste', fontsize=8, color='gray')

top8 = df.nlargest(8, 'opportunity_score')
for _, row in top8.iterrows():
    ax.annotate(row['player'].split()[-1],
                (row['undervaluation_index'], row['progression_score']),
                fontsize=8, xytext=(4, 4), textcoords='offset points')

ax.set_xlabel('Indice de sous-evaluation (valeur attendue / valeur actuelle)', fontsize=11)
ax.set_ylabel('Score de progression (performance + jeunesse)', fontsize=11)
ax.set_title('Cartographie des opportunites de recrutement\nAttaquants 18-23 ans, Top 5 ligues 2024-25',
             fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '04_bubble_opportunities.png'), bbox_inches='tight')
plt.close()
print('  04_bubble_opportunities.png OK')

# --- Fig 5: Radar top 5 joueurs ---
RADAR = ['gls_p90', 'ast_p90', 'xg_p90', 'sot_p90', 'sh_p90']
RADAR_LABELS = ['Buts/90', 'Passes D./90', 'xG/90', 'Tirs cadres/90', 'Tirs/90']
avail_radar = [m for m in RADAR if m in df_exp.columns and df_exp[m].notna().sum() > 3]
labels_radar = [RADAR_LABELS[RADAR.index(m)] for m in avail_radar]

top5 = df_exp.nlargest(5, 'opportunity_score').copy()
for m in avail_radar:
    top5[f'{m}_pct'] = top5[m].apply(lambda v: (df_exp[m] <= v).mean() * 100)

N = len(avail_radar)
angles = np.linspace(0, 2*np.pi, N, endpoint=False).tolist() + [0]
palette5 = ['#e63946', '#457b9d', '#2a9d8f', '#e9c46a', '#f4a261']

fig, axes = plt.subplots(1, len(top5), figsize=(4*len(top5), 4), subplot_kw=dict(polar=True))
if len(top5) == 1:
    axes = [axes]

for i, (ax_r, (_, row)) in enumerate(zip(axes, top5.iterrows())):
    vals = [row[f'{m}_pct'] for m in avail_radar] + [row[f'{avail_radar[0]}_pct']]
    ax_r.plot(angles, vals, color=palette5[i], linewidth=2)
    ax_r.fill(angles, vals, color=palette5[i], alpha=0.22)
    ax_r.set_xticks(angles[:-1])
    ax_r.set_xticklabels(labels_radar, fontsize=8)
    ax_r.set_ylim(0, 100)
    ax_r.set_title(
        f"{row['player']}\nEUR {row['market_value_m']:.1f}M | {int(row['age'])} ans",
        fontsize=8.5, pad=12
    )

fig.suptitle('Profil des Top 5 opportunites (percentile vs pairs)',
             fontsize=11, fontweight='bold', y=1.05)
plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '05_radar_top5.png'), bbox_inches='tight')
plt.close()
print('  05_radar_top5.png OK')

# --- Fig 6: Repartition par ligue et categorie ---
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

df_exp.groupby('league_short').size().sort_values().plot(
    kind='barh', ax=axes[0], color='steelblue', edgecolor='white'
)
axes[0].set_title('Joueurs analyses par ligue', fontsize=11, fontweight='bold')
axes[0].set_xlabel('Nombre de joueurs')

df_exp['categorie'].value_counts().plot(
    kind='bar', ax=axes[1], color=['#2a9d8f','#e9c46a','#e63946','#888'], edgecolor='white'
)
axes[1].set_title('Repartition par categorie', fontsize=11, fontweight='bold')
axes[1].set_ylabel('Nombre de joueurs')
axes[1].tick_params(axis='x', rotation=20)

plt.tight_layout()
plt.savefig(os.path.join(EXPORTS, '06_repartition_ligue_categorie.png'), bbox_inches='tight')
plt.close()
print('  06_repartition_ligue_categorie.png OK')

print('\n=== TERMINE ===')
print(f'CSV Tableau: exports/attackers_scored.csv')
print(f'Visuels: exports/*.png')
