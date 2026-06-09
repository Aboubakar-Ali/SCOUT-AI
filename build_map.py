# -*- coding: utf-8 -*-
"""
Carte Europe interactive + radars des opportunites de recrutement
Sortie : exports/07_europe_map_radar.html
"""
import sys
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.stdout.reconfigure(encoding='utf-8')

EXPORTS = 'exports'

df = pd.read_csv(os.path.join(EXPORTS, 'attackers_scored.csv'))

# ── Coordonnees des clubs ────────────────────────────────────────────────────

CLUB_COORDS = {
    # Premier League
    'Arsenal': (51.555, -0.108), 'Chelsea': (51.481, -0.191),
    'Manchester City': (53.483, -2.200), 'Manchester United': (53.463, -2.291),
    'Liverpool': (53.431, -2.961), 'Tottenham': (51.604, -0.066),
    'Newcastle': (54.975, -1.621), 'Aston Villa': (52.509, -1.885),
    'West Ham': (51.538, 0.016), 'Brighton': (50.862, -0.083),
    'Brentford': (51.491, -0.309), 'Fulham': (51.475, -0.221),
    'Wolves': (52.590, -2.130), 'Everton': (53.439, -2.966),
    'Crystal Palace': (51.398, -0.085), 'Nottm Forest': (52.940, -1.133),
    'Bournemouth': (50.735, -1.838), 'Leicester': (52.620, -1.142),
    'Ipswich': (52.055, 1.145), 'Southampton': (50.906, -1.391),
    # La Liga
    'Real Madrid': (40.453, -3.688), 'Barcelona': (41.381, 2.123),
    'Atletico Madrid': (40.436, -3.600), 'Sevilla': (37.384, -5.970),
    'Real Betis': (37.357, -5.981), 'Athletic Club': (43.264, -2.949),
    'Real Sociedad': (43.301, -1.973), 'Villarreal': (39.944, -0.104),
    'Valencia': (39.474, -0.358), 'Celta Vigo': (42.212, -8.740),
    'Osasuna': (42.797, -1.637), 'Getafe': (40.326, -3.717),
    'Rayo Vallecano': (40.392, -3.662), 'Girona': (41.961, 2.830),
    'Mallorca': (39.590, 2.661), 'Deportivo Alaves': (42.849, -2.678),
    'Leganes': (40.352, -3.765), 'Espanyol': (41.347, 2.075),
    'Real Valladolid': (41.652, -4.726), 'Las Palmas': (28.100, -15.410),
    # Bundesliga
    'Bayern Munich': (48.218, 11.625), 'Borussia Dortmund': (51.493, 7.452),
    'Bayer Leverkusen': (51.038, 7.002), 'RB Leipzig': (51.346, 12.348),
    'Frankfurt': (50.069, 8.646), 'Hoffenheim': (49.238, 8.893),
    'Freiburg': (48.021, 7.827), 'Wolfsburg': (52.432, 10.804),
    'Mainz 05': (49.984, 8.224), 'Werder Bremen': (53.066, 8.837),
    'Borussia Monchengladbach': (51.174, 6.386), 'Union Berlin': (52.457, 13.568),
    'Bochum': (51.490, 7.232), 'Augsburg': (48.323, 10.886),
    'Heidenheim': (48.673, 10.154), 'Holstein Kiel': (54.354, 10.137),
    'St. Pauli': (53.554, 9.968), 'Stuttgart': (48.792, 9.232),
    # Serie A
    'Inter Milan': (45.478, 9.124), 'AC Milan': (45.478, 9.124),
    'Juventus': (45.110, 7.641), 'Napoli': (40.828, 14.193),
    'Roma': (41.934, 12.455), 'Lazio': (41.934, 12.456),
    'Atalanta': (45.709, 9.677), 'Fiorentina': (43.781, 11.283),
    'Bologna': (44.493, 11.310), 'Torino': (45.044, 7.648),
    'Como': (45.810, 9.085), 'Udinese': (46.077, 13.187),
    'Genoa': (44.416, 8.952), 'Cagliari': (39.212, 9.133),
    'Hellas Verona': (45.435, 10.971), 'Venezia': (45.451, 12.316),
    'Empoli': (43.719, 10.949), 'Lecce': (40.352, 18.175),
    'Monza': (45.587, 9.274), 'Parma': (44.803, 10.325),
    # Ligue 1
    'Paris Saint-Germain': (48.841, 2.253), 'Marseille': (43.270, 5.396),
    'Monaco': (43.727, 7.416), 'Lyon': (45.765, 4.982),
    'Lens': (50.435, 2.814), 'Nice': (43.705, 7.259),
    'Rennes': (48.107, -1.712), 'Lille': (50.611, 3.130),
    'Strasbourg': (48.560, 7.757), 'Reims': (49.250, 4.031),
    'Montpellier': (43.622, 3.813), 'Nantes': (47.256, -1.525),
    'Toulouse': (43.583, 1.434), 'Brest': (48.389, -4.486),
    'Saint-Etienne': (45.461, 4.390), 'Auxerre': (47.799, 3.563),
    'Angers': (47.462, -0.510), 'Havre': (49.497, 0.108),
    'Saint-Etienne': (45.461, 4.390),
}

# Alias supplementaires
ALIASES = {
    'St. Pauli': (53.554, 9.968),
    'Eintracht Frankfurt': (50.069, 8.646),
    'Saint-Etienne': (45.461, 4.390),
    'Saint-Etienne': (45.461, 4.390),
}
CLUB_COORDS.update(ALIASES)

def get_coords(team_name):
    for k, v in CLUB_COORDS.items():
        if k.lower() in team_name.lower() or team_name.lower() in k.lower():
            return v
    return None

df['coords'] = df['team'].apply(get_coords)
df['lat'] = df['coords'].apply(lambda x: x[0] if x else None)
df['lon'] = df['coords'].apply(lambda x: x[1] if x else None)

df_map = df.dropna(subset=['lat', 'lon']).copy()
top20 = df.nlargest(20, 'opportunity_score').copy()
top20['lat'] = top20['team'].apply(lambda t: get_coords(t)[0] if get_coords(t) else None)
top20['lon'] = top20['team'].apply(lambda t: get_coords(t)[1] if get_coords(t) else None)
top20 = top20.dropna(subset=['lat', 'lon'])

top10 = top20.head(10).reset_index(drop=True)

# ── Couleurs par ligue ───────────────────────────────────────────────────────
LEAGUE_COLORS = {
    'Premier League': '#3d5a80',
    'La Liga':        '#e76f51',
    'Bundesliga':     '#2a9d8f',
    'Serie A':        '#023e8a',
    'Ligue 1':        '#e9c46a',
}
def lc(ligue):
    for k, v in LEAGUE_COLORS.items():
        if k.lower() in ligue.lower():
            return v
    return '#888888'

# ── Figure principale : map + radars ────────────────────────────────────────

RADAR_METRICS  = ['gls_p90', 'ast_p90', 'xg_p90', 'sot_p90', 'sh_p90']
RADAR_LABELS   = ['Buts/90', 'Passes D./90', 'xG/90', 'Tirs cadres/90', 'Tirs/90']
avail_r = [m for m in RADAR_METRICS if m in df.columns and df[m].notna().sum() > 3]
labels_r = [RADAR_LABELS[RADAR_METRICS.index(m)] for m in avail_r]

N_RADAR = min(10, len(top10))
COLS = 5
ROWS_RADAR = (N_RADAR + COLS - 1) // COLS

# Specs: 1 map row + radar rows
specs = [[{'type': 'choropleth', 'colspan': COLS}] + [None] * (COLS - 1)]
for _ in range(ROWS_RADAR):
    specs.append([{'type': 'polar'}] * COLS)

row_heights = [0.55] + [0.45 / ROWS_RADAR] * ROWS_RADAR

fig = make_subplots(
    rows=1 + ROWS_RADAR,
    cols=COLS,
    specs=specs,
    row_heights=row_heights,
    vertical_spacing=0.04,
    subplot_titles=(
        [''] +
        [f"{r['player'].split()[-1]} | {r['team']}<br>EUR {r['market_value_m']:.1f}M · {int(r['age'])} ans"
         for _, r in top10.iterrows()]
    )
)

# ── Fond de carte Europe ─────────────────────────────────────────────────────
fig.add_trace(go.Choropleth(
    locations=[], z=[], colorscale='Blues',
    showscale=False, showlegend=False,
    geo='geo'
), row=1, col=1)

# Tous les joueurs en arriere-plan (gris)
fig.add_trace(go.Scattergeo(
    lat=df_map['lat'], lon=df_map['lon'],
    mode='markers',
    marker=dict(size=5, color='lightgray', opacity=0.4),
    hoverinfo='skip',
    showlegend=False,
    geo='geo'
), row=1, col=1)

# Traces par ligue pour la legende
for league_name, color in LEAGUE_COLORS.items():
    subset = top20[top20['league'].str.contains(league_name.split()[-1], na=False)]
    if subset.empty:
        continue
    fig.add_trace(go.Scattergeo(
        lat=subset['lat'],
        lon=subset['lon'],
        mode='markers+text',
        name=league_name,
        marker=dict(
            size=subset['opportunity_score'] / 2.5,
            color=color,
            opacity=0.85,
            line=dict(color='white', width=1.5),
            sizemode='diameter',
        ),
        text=subset['player'].str.split().str[-1],
        textposition='top center',
        textfont=dict(size=9, color='black'),
        customdata=np.stack([
            subset['player'], subset['team'],
            subset['age'].astype(int).astype(str),
            subset['market_value_m'].round(1).astype(str),
            subset['expected_value_m'].round(1).astype(str),
            subset['undervaluation_index'].round(2).astype(str),
            subset['performance_score'].round(1).astype(str),
            subset['opportunity_score'].round(1).astype(str),
        ], axis=-1),
        hovertemplate=(
            '<b>%{customdata[0]}</b> · %{customdata[1]}<br>'
            'Age : %{customdata[2]} ans<br>'
            'Valeur TM : EUR %{customdata[3]}M<br>'
            'Valeur estimee : EUR %{customdata[4]}M<br>'
            'Indice sous-eval. : x%{customdata[5]}<br>'
            'Perf. score : %{customdata[6]}<br>'
            'Opportunity score : <b>%{customdata[7]}</b>'
            '<extra></extra>'
        ),
        geo='geo'
    ), row=1, col=1)

# ── Radars top 10 ────────────────────────────────────────────────────────────
PALETTE10 = [
    '#e63946','#457b9d','#2a9d8f','#e9c46a','#f4a261',
    '#8338ec','#06d6a0','#ff006e','#fb5607','#3a86ff'
]

for i, (_, row) in enumerate(top10.iterrows()):
    r_row = 2 + i // COLS
    r_col = 1 + i % COLS

    vals = []
    for m in avail_r:
        v = row[m] if pd.notna(row[m]) else 0
        pct = (df[m] <= v).mean() * 100
        vals.append(pct)
    vals_closed = vals + [vals[0]]
    theta_closed = labels_r + [labels_r[0]]

    fig.add_trace(go.Scatterpolar(
        r=vals_closed,
        theta=theta_closed,
        fill='toself',
        fillcolor=PALETTE10[i],
        line=dict(color=PALETTE10[i], width=2),
        opacity=0.6,
        showlegend=False,
        hovertemplate='%{theta}: %{r:.0f}e percentile<extra></extra>'
    ), row=r_row, col=r_col)

# ── Mise en page ─────────────────────────────────────────────────────────────
fig.update_geos(
    scope='europe',
    projection_type='natural earth',
    showland=True, landcolor='#f0f0f0',
    showocean=True, oceancolor='#d6eaf8',
    showcoastlines=True, coastlinecolor='#aaaaaa',
    showcountries=True, countrycolor='#cccccc',
    showframe=False,
    lonaxis_range=[-12, 30],
    lataxis_range=[35, 58],
    bgcolor='white',
    resolution=50,
)

# Axes polaires uniformes
for i in range(1, N_RADAR + 1):
    polar_key = 'polar' if i == 1 else f'polar{i}'
    fig.update_layout(**{
        polar_key: dict(
            radialaxis=dict(visible=False, range=[0, 100]),
            angularaxis=dict(tickfont=dict(size=8)),
            bgcolor='rgba(0,0,0,0)',
        )
    })

fig.update_layout(
    title=dict(
        text='<b>Cartographie des opportunites de recrutement — Attaquants 18-23 ans, Top 5 ligues 2024-25</b><br>'
             '<sup>Taille des bulles = Opportunity Score | Couleur = Ligue | Radars = percentile vs pairs</sup>',
        x=0.5, xanchor='center', font=dict(size=15)
    ),
    legend=dict(
        title='<b>Ligue</b>',
        orientation='v', x=1.01, y=0.95,
        font=dict(size=11),
        bgcolor='rgba(255,255,255,0.8)',
        bordercolor='lightgray', borderwidth=1
    ),
    margin=dict(l=0, r=120, t=80, b=20),
    paper_bgcolor='white',
    height=950,
    width=1400,
)

# Titres des sous-graphes (radars) en plus petit
for ann in fig.layout.annotations:
    if ann.text and ('EUR' in ann.text or 'ans' in ann.text):
        ann.font = dict(size=8.5)

out_path = os.path.join(EXPORTS, '07_europe_map_radar.html')
fig.write_html(out_path, include_plotlyjs='cdn', full_html=True)
print(f'Carte generee : {out_path}')
print(f'Top {N_RADAR} joueurs cartographies avec radars de percentile.')
