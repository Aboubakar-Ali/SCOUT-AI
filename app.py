# -*- coding: utf-8 -*-
"""
Scout Dashboard - Dark Theme
Attaquants sous-evalues | Top 5 ligues | 18-23 ans | 2024-25

Lancer : python app.py
Ouvrir : http://127.0.0.1:8050
"""
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, dash_table
import dash_bootstrap_components as dbc

# ── Palette dark ─────────────────────────────────────────────────────────────

BG_PAGE   = '#0d0f1a'
BG_CARD   = '#151827'
BG_PLOT   = '#151827'
BG_SIDEBAR= '#0a0c14'
BORDER    = '#252840'
TEXT_PRI  = '#e8eaf6'
TEXT_MUT  = '#8b90b8'
ACCENT    = '#7c83fd'
NEON_GRN  = '#00f5c4'
NEON_ORG  = '#ff6b35'
NEON_YEL  = '#ffd166'
NEON_RED  = '#ef476f'
NEON_BLU  = '#118ab2'

LEAGUE_COLORS = {
    'Premier League': '#7c83fd',
    'La Liga':        '#ff6b35',
    'Bundesliga':     '#00f5c4',
    'Serie A':        '#ffd166',
    'Ligue 1':        '#ef476f',
}
CAT_COLORS = {
    'Pepite':       NEON_GRN,
    'Opportunite':  NEON_YEL,
    'A surveiller': '#555b7a',
    'Surcote':      NEON_RED,
}

def lc(ligue):
    for k, v in LEAGUE_COLORS.items():
        if k.lower() in str(ligue).lower():
            return v
    return '#888'

# ── Donnees ───────────────────────────────────────────────────────────────────

BASE = os.path.dirname(__file__)
df = pd.read_csv(os.path.join(BASE, 'exports', 'attackers_scored.csv'))

COORDS = {
    'Arsenal':(51.555,-0.108),'Chelsea':(51.481,-0.191),'Manchester City':(53.483,-2.200),
    'Manchester United':(53.463,-2.291),'Liverpool':(53.431,-2.961),'Tottenham':(51.604,-0.066),
    'Newcastle':(54.975,-1.621),'Aston Villa':(52.509,-1.885),'West Ham':(51.538,0.016),
    'Brighton':(50.862,-0.083),'Brentford':(51.491,-0.309),'Fulham':(51.475,-0.221),
    'Wolves':(52.590,-2.130),'Everton':(53.439,-2.966),'Crystal Palace':(51.398,-0.085),
    'Nottm Forest':(52.940,-1.133),'Bournemouth':(50.735,-1.838),'Leicester':(52.620,-1.142),
    'Ipswich':(52.055,1.145),'Southampton':(50.906,-1.391),
    'Real Madrid':(40.453,-3.688),'Barcelona':(41.381,2.123),'Atletico Madrid':(40.436,-3.600),
    'Sevilla':(37.384,-5.970),'Real Betis':(37.357,-5.981),'Athletic Club':(43.264,-2.949),
    'Real Sociedad':(43.301,-1.973),'Villarreal':(39.944,-0.104),'Valencia':(39.474,-0.358),
    'Celta Vigo':(42.212,-8.740),'Osasuna':(42.797,-1.637),'Getafe':(40.326,-3.717),
    'Rayo Vallecano':(40.392,-3.662),'Girona':(41.961,2.830),'Mallorca':(39.590,2.661),
    'Deportivo Alaves':(42.849,-2.678),'Leganes':(40.352,-3.765),'Espanyol':(41.347,2.075),
    'Real Valladolid':(41.652,-4.726),'Las Palmas':(28.100,-15.410),
    'Bayern Munich':(48.218,11.625),'Borussia Dortmund':(51.493,7.452),
    'Bayer Leverkusen':(51.038,7.002),'RB Leipzig':(51.346,12.348),
    'Frankfurt':(50.069,8.646),'Eintracht Frankfurt':(50.069,8.646),
    'Hoffenheim':(49.238,8.893),'Freiburg':(48.021,7.827),'Wolfsburg':(52.432,10.804),
    'Mainz 05':(49.984,8.224),'Werder Bremen':(53.066,8.837),'Bochum':(51.490,7.232),
    'Augsburg':(48.323,10.886),'Heidenheim':(48.673,10.154),'Holstein Kiel':(54.354,10.137),
    'St. Pauli':(53.554,9.968),'Stuttgart':(48.792,9.232),
    'Borussia Monchengladbach':(51.174,6.386),'Union Berlin':(52.457,13.568),
    'Inter Milan':(45.478,9.124),'AC Milan':(45.478,9.125),'Juventus':(45.110,7.641),
    'Napoli':(40.828,14.193),'Roma':(41.934,12.455),'Lazio':(41.934,12.456),
    'Atalanta':(45.709,9.677),'Fiorentina':(43.781,11.283),'Bologna':(44.493,11.310),
    'Torino':(45.044,7.648),'Como':(45.810,9.085),'Udinese':(46.077,13.187),
    'Genoa':(44.416,8.952),'Cagliari':(39.212,9.133),'Hellas Verona':(45.435,10.971),
    'Venezia':(45.451,12.316),'Empoli':(43.719,10.949),'Lecce':(40.352,18.175),
    'Monza':(45.587,9.274),'Parma':(44.803,10.325),
    'Paris Saint-Germain':(48.841,2.253),'Marseille':(43.270,5.396),
    'Monaco':(43.727,7.416),'Lyon':(45.765,4.982),'Lens':(50.435,2.814),
    'Nice':(43.705,7.259),'Rennes':(48.107,-1.712),'Lille':(50.611,3.130),
    'Strasbourg':(48.560,7.757),'Reims':(49.250,4.031),'Montpellier':(43.622,3.813),
    'Nantes':(47.256,-1.525),'Toulouse':(43.583,1.434),'Brest':(48.389,-4.486),
    'Saint-Etienne':(45.461,4.390),'Auxerre':(47.799,3.563),
    'Angers':(47.462,-0.510),'Le Havre':(49.497,0.108),
}

def get_coords(team):
    for k, v in COORDS.items():
        if k.lower() in team.lower() or team.lower() in k.lower():
            return v
    return (None, None)

df['lat'] = df['team'].apply(lambda t: get_coords(t)[0])
df['lon'] = df['team'].apply(lambda t: get_coords(t)[1])

RADAR_M = ['gls_p90','ast_p90','xg_p90','sot_p90','sh_p90']
RADAR_L = ['Buts/90','Passes D./90','xG/90','Tirs cadres/90','Tirs/90']
avail_r = [m for m in RADAR_M if m in df.columns and df[m].notna().sum() > 3]
labels_r = [RADAR_L[RADAR_M.index(m)] for m in avail_r]

LEAGUES = sorted(df['league_short'].dropna().unique())
CATS    = sorted(df['categorie'].dropna().unique())
AGE_MIN, AGE_MAX = int(df['age'].min()), int(df['age'].max())
VAL_MAX = int(df['market_value_m'].max()) + 5

# ── CSS inline global ─────────────────────────────────────────────────────────

DARK_TABLE_CSS = {
    'overflowX': 'auto',
    'backgroundColor': BG_CARD,
    'border': f'1px solid {BORDER}',
    'borderRadius': '8px',
}

# ── App ───────────────────────────────────────────────────────────────────────

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG],
    suppress_callback_exceptions=True,
)
app.title = "Scout Dashboard | Dark"

# ── Composants sidebar ────────────────────────────────────────────────────────

def sidebar_label(text):
    return html.P(text, style={'color': TEXT_MUT, 'fontSize': '11px',
                                'fontWeight': '600', 'letterSpacing': '1px',
                                'textTransform': 'uppercase', 'marginBottom': '6px'})

def divider():
    return html.Hr(style={'borderColor': BORDER, 'margin': '14px 0'})

SIDEBAR = html.Div([
    # Logo / titre
    html.Div([
        html.Span("⚽", style={'fontSize': '22px'}),
        html.Span(" SCOUT AI", style={
            'color': ACCENT, 'fontWeight': '800',
            'fontSize': '15px', 'letterSpacing': '2px', 'marginLeft': '6px'
        }),
    ], style={'marginBottom': '4px'}),
    html.P("Transfer Intelligence", style={'color': TEXT_MUT, 'fontSize': '10px',
                                            'letterSpacing': '1px', 'marginBottom': '20px'}),
    divider(),

    sidebar_label("Ligue"),
    dcc.Checklist(
        id='filter-league',
        options=[{'label': html.Span(l, style={'color': lc(l), 'fontWeight': '600',
                                                'fontSize': '12px'}), 'value': l}
                 for l in LEAGUES],
        value=LEAGUES,
        inputStyle={'marginRight': '8px', 'accentColor': ACCENT},
        labelStyle={'display': 'block', 'marginBottom': '6px'},
    ),
    divider(),

    sidebar_label("Categorie"),
    dcc.Checklist(
        id='filter-cat',
        options=[{'label': html.Span(c, style={'color': CAT_COLORS.get(c, TEXT_MUT),
                                                'fontSize': '12px'}), 'value': c}
                 for c in CATS],
        value=CATS,
        inputStyle={'marginRight': '8px', 'accentColor': ACCENT},
        labelStyle={'display': 'block', 'marginBottom': '6px'},
    ),
    divider(),

    sidebar_label("Age"),
    dcc.RangeSlider(
        id='filter-age', min=AGE_MIN, max=AGE_MAX, step=1,
        value=[AGE_MIN, AGE_MAX],
        marks={i: {'label': str(i), 'style': {'color': TEXT_MUT, 'fontSize': '10px'}}
               for i in range(AGE_MIN, AGE_MAX + 1)},
        tooltip={'placement': 'bottom', 'always_visible': False},
    ),
    divider(),

    sidebar_label("Valeur max (EUR M)"),
    dcc.Slider(
        id='filter-val', min=0, max=VAL_MAX, step=5, value=VAL_MAX,
        marks={0: {'label': '0', 'style': {'color': TEXT_MUT, 'fontSize': '10px'}},
               VAL_MAX: {'label': f'{VAL_MAX}M', 'style': {'color': TEXT_MUT, 'fontSize': '10px'}}},
        tooltip={'placement': 'bottom', 'always_visible': False},
    ),
], style={
    'backgroundColor': BG_SIDEBAR,
    'padding': '20px 14px',
    'minHeight': '100vh',
    'borderRight': f'1px solid {BORDER}',
})

# ── KPI card ──────────────────────────────────────────────────────────────────

def kpi_card(title, value, color, icon):
    return dbc.Col(html.Div([
        html.Div([
            html.Span(icon, style={'fontSize': '20px'}),
        ], style={'marginBottom': '6px'}),
        html.P(title, style={'color': TEXT_MUT, 'fontSize': '10px', 'fontWeight': '600',
                              'letterSpacing': '1px', 'textTransform': 'uppercase', 'margin': '0'}),
        html.H4(value, style={'color': color, 'fontWeight': '800', 'margin': '2px 0 0 0',
                               'fontSize': '22px'}),
    ], style={
        'backgroundColor': BG_CARD,
        'border': f'1px solid {BORDER}',
        'borderTop': f'3px solid {color}',
        'borderRadius': '8px',
        'padding': '14px 16px',
    }), md=3)

# ── Tabs ──────────────────────────────────────────────────────────────────────

TAB_STYLE = {
    'backgroundColor': BG_CARD,
    'color': TEXT_MUT,
    'border': f'1px solid {BORDER}',
    'borderRadius': '6px 6px 0 0',
    'padding': '8px 18px',
    'fontSize': '12px',
    'fontWeight': '600',
    'letterSpacing': '0.5px',
}
TAB_SELECTED = {
    **TAB_STYLE,
    'backgroundColor': ACCENT,
    'color': '#fff',
    'borderColor': ACCENT,
}

TABS = dcc.Tabs(id='tabs', value='tab-map', children=[
    dcc.Tab(label='Carte Europe',        value='tab-map',     style=TAB_STYLE, selected_style=TAB_SELECTED),
    dcc.Tab(label='Performance / Valeur',value='tab-scatter', style=TAB_STYLE, selected_style=TAB_SELECTED),
    dcc.Tab(label='Top Opportunites',    value='tab-bar',     style=TAB_STYLE, selected_style=TAB_SELECTED),
    dcc.Tab(label='Radars',              value='tab-radar',   style=TAB_STYLE, selected_style=TAB_SELECTED),
    dcc.Tab(label='Tableau detail',      value='tab-table',   style=TAB_STYLE, selected_style=TAB_SELECTED),
], style={'marginBottom': '0'})

# ── Layout ────────────────────────────────────────────────────────────────────

app.layout = html.Div([
    dbc.Row([
        # Sidebar
        dbc.Col(SIDEBAR, width=2, style={'padding': '0'}),

        # Main content
        dbc.Col([
            # Header
            html.Div([
                html.Div([
                    html.H4("Transfer Scout Dashboard",
                            style={'color': TEXT_PRI, 'fontWeight': '800',
                                   'margin': '0', 'fontSize': '18px'}),
                    html.P("Attaquants sous-evalues  |  Top 5 ligues europeennes  |  18-23 ans  |  2024-25",
                           style={'color': TEXT_MUT, 'margin': '2px 0 0 0', 'fontSize': '11px',
                                  'letterSpacing': '0.5px'}),
                ]),
            ], style={'padding': '16px 20px 12px', 'borderBottom': f'1px solid {BORDER}'}),

            # KPIs
            html.Div(id='kpi-row', style={'padding': '16px 20px 0'}),

            # Tabs + content
            html.Div([
                TABS,
                html.Div(id='tab-content', style={
                    'backgroundColor': BG_CARD,
                    'border': f'1px solid {BORDER}',
                    'borderTop': 'none',
                    'borderRadius': '0 0 8px 8px',
                    'padding': '16px',
                }),
            ], style={'padding': '16px 20px 20px'}),

        ], width=10, style={'padding': '0', 'backgroundColor': BG_PAGE}),
    ], style={'margin': '0'}),
], style={'backgroundColor': BG_PAGE, 'minHeight': '100vh', 'fontFamily': 'Inter, sans-serif'})


# ── Helpers ───────────────────────────────────────────────────────────────────

def filter_df(leagues, cats, age, val):
    mask = (
        df['league_short'].isin(leagues or []) &
        df['categorie'].isin(cats or []) &
        df['age'].between(age[0], age[1]) &
        (df['market_value_m'] <= val)
    )
    return df[mask].copy()

def dark_layout(fig, height=500):
    fig.update_layout(
        height=height,
        plot_bgcolor=BG_PLOT,
        paper_bgcolor=BG_CARD,
        font=dict(color=TEXT_PRI, family='Inter, sans-serif'),
        margin=dict(l=50, r=20, t=20, b=50),
        legend=dict(
            bgcolor='rgba(21,24,39,0.8)',
            bordercolor=BORDER, borderwidth=1,
            font=dict(color=TEXT_PRI, size=11),
        ),
    )
    fig.update_xaxes(gridcolor='#252840', zerolinecolor='#252840',
                     tickfont=dict(color=TEXT_MUT), title_font=dict(color=TEXT_MUT))
    fig.update_yaxes(gridcolor='#252840', zerolinecolor='#252840',
                     tickfont=dict(color=TEXT_MUT), title_font=dict(color=TEXT_MUT))
    return fig

INPUTS = [
    Input('filter-league', 'value'),
    Input('filter-cat',    'value'),
    Input('filter-age',    'value'),
    Input('filter-val',    'value'),
]

# ── KPI callback ──────────────────────────────────────────────────────────────

@app.callback(Output('kpi-row', 'children'), INPUTS)
def update_kpis(leagues, cats, age, val):
    d = filter_df(leagues, cats, age, val)
    pepites  = (d['categorie'] == 'Pepite').sum()
    med_val  = d['market_value_m'].median() if len(d) else 0
    med_ui   = d['undervaluation_index'].median() if len(d) else 0
    best     = d.nlargest(1,'opportunity_score')['player'].values[0].split()[-1] if len(d) else '-'
    return dbc.Row([
        kpi_card("Joueurs analyses",       str(len(d)),        ACCENT,    ""),
        kpi_card("Pepites identifiees",    str(pepites),       NEON_GRN,  ""),
        kpi_card("Valeur med. (EUR M)",    f"{med_val:.1f}M",  NEON_YEL,  ""),
        kpi_card("Meilleure opportunite",  best,               NEON_ORG,  ""),
    ], className='g-3 mb-0')

# ── Tab callback ──────────────────────────────────────────────────────────────

@app.callback(
    Output('tab-content', 'children'),
    [Input('tabs', 'value')] + [i for i in INPUTS]
)
def render_tab(tab, leagues, cats, age, val):
    d = filter_df(leagues, cats, age, val)

    # ── CARTE ────────────────────────────────────────────────────────────────
    if tab == 'tab-map':
        dm = d.dropna(subset=['lat','lon'])
        fig = go.Figure()
        for league, grp in dm.groupby('league_short'):
            color = lc(league)
            fig.add_trace(go.Scattergeo(
                lat=grp['lat'], lon=grp['lon'],
                mode='markers+text',
                name=league,
                marker=dict(
                    size=grp['opportunity_score'] / 2.2,
                    color=color, opacity=0.9,
                    line=dict(color=BG_PAGE, width=1.5),
                    sizemode='diameter',
                ),
                text=grp.apply(
                    lambda r: r['player'].split()[-1]
                    if r['opportunity_score'] > d['opportunity_score'].quantile(0.78) else '',
                    axis=1
                ),
                textposition='top center',
                textfont=dict(size=9, color=TEXT_PRI),
                customdata=np.stack([
                    grp['player'], grp['team'],
                    grp['age'].astype(int).astype(str),
                    grp['market_value_m'].round(1).astype(str),
                    grp['undervaluation_index'].round(2).astype(str),
                    grp['opportunity_score'].round(1).astype(str),
                    grp['categorie'],
                ], axis=-1),
                hovertemplate=(
                    '<b style="color:white">%{customdata[0]}</b>  %{customdata[1]}<br>'
                    'Age : %{customdata[2]} ans<br>'
                    'Valeur TM : EUR %{customdata[3]}M<br>'
                    'Indice sous-eval : <b>x%{customdata[4]}</b><br>'
                    'Opp. score : <b>%{customdata[5]}</b><br>'
                    '<i>%{customdata[6]}</i>'
                    '<extra></extra>'
                ),
            ))
        fig.update_geos(
            scope='europe',
            projection_type='natural earth',
            showland=True,  landcolor='#1c1f33',
            showocean=True, oceancolor='#0d0f1a',
            showcoastlines=True, coastlinecolor='#2e3255',
            showcountries=True, countrycolor='#2a2e50',
            lonaxis_range=[-12, 30], lataxis_range=[35, 58],
            showframe=False,
            bgcolor=BG_CARD,
        )
        fig.update_layout(
            height=520,
            paper_bgcolor=BG_CARD,
            margin=dict(l=0, r=0, t=0, b=0),
            legend=dict(
                title=dict(text='Ligue', font=dict(color=TEXT_MUT, size=11)),
                bgcolor='rgba(13,15,26,0.85)', bordercolor=BORDER, borderwidth=1,
                font=dict(color=TEXT_PRI, size=11), x=1.01, y=1,
            ),
            font=dict(color=TEXT_PRI),
        )
        return dcc.Graph(figure=fig, config={'displayModeBar': False})

    # ── SCATTER ──────────────────────────────────────────────────────────────
    elif tab == 'tab-scatter':
        fig = go.Figure()
        for league, grp in d.groupby('league_short'):
            fig.add_trace(go.Scatter(
                x=grp['performance_score'], y=grp['market_value_m'],
                mode='markers', name=league,
                marker=dict(
                    size=grp['minutes'] / 80,
                    color=lc(league), opacity=0.8,
                    line=dict(color=BG_PAGE, width=0.8),
                    sizemode='diameter',
                ),
                customdata=np.stack([
                    grp['player'], grp['team'],
                    grp['age'].astype(int).astype(str),
                    grp['market_value_m'].round(1).astype(str),
                    grp['expected_value_m'].round(1).astype(str),
                    grp['undervaluation_index'].round(2).astype(str),
                    grp['opportunity_score'].round(1).astype(str),
                ], axis=-1),
                hovertemplate=(
                    '<b>%{customdata[0]}</b> | %{customdata[1]}<br>'
                    'Age: %{customdata[2]} ans<br>'
                    'Valeur TM: EUR %{customdata[3]}M<br>'
                    'Valeur estimee: EUR %{customdata[4]}M  (x%{customdata[5]})<br>'
                    'Opp. score: <b>%{customdata[6]}</b><extra></extra>'
                ),
            ))
        ds = d[['performance_score','expected_value_m']].sort_values('performance_score')
        fig.add_trace(go.Scatter(
            x=ds['performance_score'], y=ds['expected_value_m'],
            mode='lines', name='Valeur estimee',
            line=dict(color=ACCENT, dash='dash', width=1.5),
            hoverinfo='skip',
        ))
        for _, row in d.nlargest(8, 'opportunity_score').iterrows():
            fig.add_annotation(
                x=row['performance_score'], y=row['market_value_m'],
                text=row['player'].split()[-1],
                showarrow=False, yshift=10,
                font=dict(size=9, color=TEXT_PRI),
            )
        fig = dark_layout(fig)
        fig.update_layout(
            xaxis_title='Score de performance (0-100)',
            yaxis_title='Valeur marchande (EUR M)',
        )
        return dcc.Graph(figure=fig, config={'displayModeBar': False})

    # ── BAR ───────────────────────────────────────────────────────────────────
    elif tab == 'tab-bar':
        top = d.nlargest(15, 'opportunity_score').sort_values('opportunity_score')
        label = top['player'] + '   ' + top['league_short'] + '  |  ' + top['age'].astype(int).astype(str) + ' ans'
        colorscale = [
            [0.0, NEON_RED],
            [0.4, NEON_YEL],
            [0.7, NEON_GRN],
            [1.0, ACCENT],
        ]
        fig = go.Figure(go.Bar(
            x=top['opportunity_score'], y=label,
            orientation='h',
            marker=dict(
                color=top['undervaluation_index'],
                colorscale=colorscale,
                showscale=True,
                colorbar=dict(
                    title=dict(text='Indice<br>sous-eval.', font=dict(color=TEXT_MUT, size=10)),
                    tickfont=dict(color=TEXT_MUT), thickness=12,
                    bgcolor=BG_CARD, bordercolor=BORDER,
                ),
                line=dict(color=BG_PAGE, width=0.5),
            ),
            customdata=np.stack([
                top['player'], top['team'],
                top['market_value_m'].round(1).astype(str),
                top['expected_value_m'].round(1).astype(str),
                top['undervaluation_index'].round(2).astype(str),
            ], axis=-1),
            hovertemplate=(
                '<b>%{customdata[0]}</b> | %{customdata[1]}<br>'
                'Valeur TM: EUR %{customdata[2]}M<br>'
                'Valeur estimee: EUR %{customdata[3]}M<br>'
                'Indice sous-eval: <b>x%{customdata[4]}</b><extra></extra>'
            ),
            text=top.apply(
                lambda r: f"EUR {r['market_value_m']:.0f}M  x{r['undervaluation_index']:.1f}", axis=1),
            textposition='outside',
            textfont=dict(size=9, color=TEXT_MUT),
        ))
        fig = dark_layout(fig, height=520)
        fig.update_layout(
            xaxis_title='Opportunity Score',
            xaxis_range=[0, top['opportunity_score'].max() * 1.22],
            margin=dict(l=260, r=80, t=20, b=40),
        )
        return dcc.Graph(figure=fig, config={'displayModeBar': False})

    # ── RADAR ────────────────────────────────────────────────────────────────
    elif tab == 'tab-radar':
        top5 = d.nlargest(5, 'opportunity_score').reset_index(drop=True)
        specs = [[{'type': 'polar'}] * 5]
        titles = [
            f"{r['player'].split()[-1]}<br><sup style='color:{TEXT_MUT}'>"
            f"EUR {r['market_value_m']:.1f}M | {int(r['age'])} ans</sup>"
            for _, r in top5.iterrows()
        ]
        fig = make_subplots(rows=1, cols=5, specs=specs, subplot_titles=titles)
        palette = [NEON_RED, ACCENT, NEON_GRN, NEON_YEL, NEON_ORG]
        for i, (_, row) in enumerate(top5.iterrows()):
            vals = []
            for m in avail_r:
                v = row.get(m, 0)
                v = 0 if pd.isna(v) else v
                vals.append((d[m] <= v).mean() * 100)
            vals_c  = vals + [vals[0]]
            theta_c = labels_r + [labels_r[0]]
            fig.add_trace(go.Scatterpolar(
                r=vals_c, theta=theta_c,
                fill='toself',
                fillcolor=palette[i],
                line=dict(color=palette[i], width=2.5),
                opacity=0.45,
                showlegend=False,
                hovertemplate='%{theta}: %{r:.0f}e percentile<extra></extra>',
            ), row=1, col=i + 1)

        for i in range(1, 6):
            pk = 'polar' if i == 1 else f'polar{i}'
            fig.update_layout(**{pk: dict(
                radialaxis=dict(
                    visible=True, range=[0, 100],
                    gridcolor='#252840', linecolor='#252840',
                    tickfont=dict(color='#444', size=7),
                ),
                angularaxis=dict(
                    tickfont=dict(size=9, color=TEXT_MUT),
                    linecolor='#252840', gridcolor='#252840',
                ),
                bgcolor=BG_PLOT,
            )})

        fig.update_layout(
            height=380,
            paper_bgcolor=BG_CARD,
            margin=dict(l=20, r=20, t=70, b=10),
            font=dict(color=TEXT_PRI),
        )
        for ann in fig.layout.annotations:
            ann.font = dict(size=10, color=TEXT_PRI)

        return html.Div([
            html.P("Percentile de chaque metrique vs tous les attaquants 18-23 analyses.",
                   style={'color': TEXT_MUT, 'fontSize': '11px', 'marginBottom': '8px'}),
            dcc.Graph(figure=fig, config={'displayModeBar': False}),
        ])

    # ── TABLE ────────────────────────────────────────────────────────────────
    elif tab == 'tab-table':
        cols = ['player','team','league_short','age','nationality',
                'market_value_m','expected_value_m','undervaluation_index',
                'performance_score','opportunity_score','categorie']
        cols = [c for c in cols if c in d.columns]
        dt = d[cols].sort_values('opportunity_score', ascending=False).round(2)
        return dash_table.DataTable(
            data=dt.to_dict('records'),
            columns=[{'name': c.replace('_',' ').title(), 'id': c} for c in cols],
            sort_action='native',
            filter_action='native',
            page_size=20,
            style_table=DARK_TABLE_CSS,
            style_header={
                'backgroundColor': '#0d0f1a',
                'color': TEXT_MUT,
                'fontWeight': '700',
                'fontSize': '11px',
                'letterSpacing': '0.5px',
                'textTransform': 'uppercase',
                'border': f'1px solid {BORDER}',
            },
            style_cell={
                'backgroundColor': BG_CARD,
                'color': TEXT_PRI,
                'fontSize': '12px',
                'padding': '8px 12px',
                'border': f'1px solid {BORDER}',
                'textAlign': 'left',
            },
            style_data_conditional=[
                {'if': {'filter_query': '{categorie} = "Pepite"'},
                 'color': NEON_GRN, 'fontWeight': '700'},
                {'if': {'filter_query': '{categorie} = "Opportunite"'},
                 'color': NEON_YEL},
                {'if': {'filter_query': '{categorie} = "Surcote"'},
                 'color': NEON_RED},
                {'if': {'row_index': 'odd'},
                 'backgroundColor': '#111320'},
            ],
            style_filter={
                'backgroundColor': BG_SIDEBAR,
                'color': TEXT_PRI,
                'border': f'1px solid {BORDER}',
            },
        )

    return html.Div("Onglet inconnu", style={'color': TEXT_MUT})


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print("\n  Dashboard lance sur http://127.0.0.1:8050\n")
    app.run(debug=False, host='127.0.0.1', port=8050)
