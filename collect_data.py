# -*- coding: utf-8 -*-
"""
Collecte FBref + Transfermarkt
Attaquants 18-23 ans, Top 5 ligues, saison 2024-25
"""
import re
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
import soccerdata as sd
import time
import os
import sys
import warnings

warnings.filterwarnings('ignore')

# Force UTF-8 output on Windows
sys.stdout.reconfigure(encoding='utf-8')

DATA_RAW = 'data/raw'
os.makedirs(DATA_RAW, exist_ok=True)

LEAGUES = [
    'ENG-Premier League',
    'ESP-La Liga',
    'GER-Bundesliga',
    'ITA-Serie A',
    'FRA-Ligue 1',
]
SEASON = '2425'

# -- 1. FBref -----------------------------------------------------------------

print('\n=== COLLECTE FBREF ===')
fbref = sd.FBref(leagues=LEAGUES, seasons=SEASON)

STAT_TYPES = ['standard', 'shooting', 'playing_time', 'misc']

for stat in STAT_TYPES:
    path = os.path.join(DATA_RAW, f'fbref_{stat}.csv')
    if os.path.exists(path):
        print(f'  {stat}: cache OK')
        continue
    print(f'  Collecte {stat}...', end=' ', flush=True)
    df = fbref.read_player_season_stats(stat_type=stat)
    df.to_csv(path)
    print(f'OK ({df.shape[0]} lignes)')
    time.sleep(2)

print('FBref OK.')

# -- 2. Transfermarkt - scraping par squad ------------------------------------

print('\n=== COLLECTE TRANSFERMARKT ===')

TM_LEAGUES = {
    'Premier League': ('premier-league', 'GB1'),
    'La Liga':        ('primera-division', 'ES1'),
    'Bundesliga':     ('bundesliga', 'L1'),
    'Serie A':        ('serie-a', 'IT1'),
    'Ligue 1':        ('ligue-1', 'FR1'),
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}


def parse_market_value(val_str):
    if not val_str or val_str.strip() in ('-', ''):
        return np.nan
    s = val_str.replace('\xa0', '').replace('€', '').replace('$', '').strip()
    try:
        if 'm' in s:
            return float(s.replace('m', ''))
        elif 'k' in s:
            return float(s.replace('k', '')) / 1000
    except ValueError:
        pass
    return np.nan


def get_club_list(league_url, league_id, season='2024'):
    url = (f'https://www.transfermarkt.com/{league_url}/startseite'
           f'/wettbewerb/{league_id}/saison_id/{season}')
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(r.content, 'html.parser')
        clubs, seen = [], set()
        for a in soup.select('table.items td.hauptlink a[href*="/startseite/verein/"]'):
            href = a.get('href', '')
            parts = href.strip('/').split('/')
            if 'verein' in parts:
                idx = parts.index('verein')
                cid = parts[idx + 1] if idx + 1 < len(parts) else None
                if cid and cid not in seen:
                    seen.add(cid)
                    clubs.append({
                        'slug': parts[0],
                        'id': cid,
                        'name': a.text.strip(),
                    })
        return clubs
    except Exception as e:
        print(f'    Erreur clubs: {e}')
        return []


def scrape_squad(club_slug, club_id, club_name, league_name, season='2024'):
    url = (f'https://www.transfermarkt.com/{club_slug}/kader'
           f'/verein/{club_id}/saison_id/{season}/plus/1')
    players = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        if r.status_code != 200:
            return players
        soup = BeautifulSoup(r.content, 'html.parser')
        rows = soup.select('table.items tbody tr.odd, table.items tbody tr.even')

        for row in rows:
            try:
                name_tag = row.select_one('td table.inline-table td.hauptlink a')
                pos_tag  = row.select_one('td table.inline-table tr:nth-child(2) td')
                age_tds  = row.select('td.zentriert')
                val_tag  = row.select_one('td.rechts.hauptlink')

                if not name_tag:
                    continue

                name = name_tag.text.strip()
                pos  = pos_tag.text.strip().lower() if pos_tag else ''

                age_text = age_tds[1].text.strip() if len(age_tds) > 1 else ''
                m = re.search(r'\((\d+)\)', age_text)
                age = int(m.group(1)) if m else None

                mv = parse_market_value(val_tag.text.strip() if val_tag else '')

                nat_imgs = row.select('td.zentriert img.flaggenrahmen')
                nationality = nat_imgs[0].get('title', '') if nat_imgs else ''

                players.append({
                    'name': name,
                    'age': age,
                    'position_tm': pos,
                    'club': club_name,
                    'nationality': nationality,
                    'market_value_m': mv,
                    'tm_url': name_tag.get('href', ''),
                    'league': league_name,
                })
            except Exception:
                continue
    except Exception as e:
        print(f'      Erreur {club_name}: {e}')
    return players


tm_path = os.path.join(DATA_RAW, 'transfermarkt_players.csv')

if os.path.exists(tm_path):
    print('  TM: cache OK')
else:
    all_players = []
    for league_name, (league_url, league_id) in TM_LEAGUES.items():
        print(f'  {league_name}...')
        clubs = get_club_list(league_url, league_id)
        print(f'    {len(clubs)} clubs')
        time.sleep(2)

        for club in clubs:
            squad = scrape_squad(club['slug'], club['id'], club['name'], league_name)
            all_players.extend(squad)
            time.sleep(1.5)

        print(f'    -> {len(all_players)} joueurs cumules')
        time.sleep(3)

    df_tm = pd.DataFrame(all_players)
    df_tm.to_csv(tm_path, index=False, encoding='utf-8-sig')
    print(f'  Total: {len(df_tm)} joueurs')

    att_18_23 = df_tm[
        df_tm['age'].between(18, 23) &
        df_tm['position_tm'].str.contains('forward|winger|striker|attacking', na=False)
    ]
    print(f'  Attaquants 18-23: {len(att_18_23)}')

# Export filtre attaquants 18-23
tm_att_path = os.path.join(DATA_RAW, 'transfermarkt_attackers.csv')
if not os.path.exists(tm_att_path) and os.path.exists(tm_path):
    df_tm = pd.read_csv(tm_path)
    mask = (
        df_tm['age'].between(18, 23) &
        df_tm['position_tm'].str.contains('forward|winger|striker|attacking', case=False, na=False)
    )
    df_tm[mask].to_csv(tm_att_path, index=False, encoding='utf-8-sig')

print('\n=== COLLECTE TERMINEE ===')
for f in os.listdir(DATA_RAW):
    size = os.path.getsize(os.path.join(DATA_RAW, f))
    print(f'  {f} ({size/1024:.0f} KB)')
