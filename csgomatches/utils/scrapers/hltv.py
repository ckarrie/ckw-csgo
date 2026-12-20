import asyncio
import json
import logging
import re
from datetime import datetime, timedelta, timezone as dt_timezone
from urllib.parse import urlparse

import requests
import websockets
from bs4 import BeautifulSoup
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from ... import models


logger = logging.getLogger(__name__)


HLTV_MATCH_URL_RE = re.compile(r'/matches/(?P<id>\d+)/')
HLTV_BIG_TEAM_IDS = {7532, 10254, 11718}
HLTV_TEAM_NAME_ALIASES = {7187: ('Nexus Gaming',)}


class HLTVFetchError(Exception):
    pass


def put_big_team_first(lineups: list) -> list:
    if len(lineups) != 2:
        return lineups
    if lineups[1] and (
        not lineups[0] or (
            lineups[1].team.hltv_id in HLTV_BIG_TEAM_IDS
            and lineups[0].team.hltv_id not in HLTV_BIG_TEAM_IDS
        )
    ):
        return [lineups[1], lineups[0]]
    return lineups


def ensure_match_maps(match, bestof: int, started_at, maps: list | None = None) -> None:
    map_names_by_nr = {
        map_data['map_nr']: map_data['name']
        for map_data in (maps or [])
        if map_data.get('map_nr') and map_data.get('name')
    }
    base_start = started_at or timezone.now()

    for map_nr in range(1, bestof + 1):
        existing_map = match.matchmap_set.filter(map_nr=map_nr).first()
        if existing_map:
            continue

        played_map = None
        map_name = map_names_by_nr.get(map_nr)
        if map_name:
            played_map, _ = models.Map.objects.get_or_create(
                name=map_name,
                defaults={'cs_name': 'de_' + map_name.lower()},
            )

        models.MatchMap.objects.create(
            match=match,
            played_map=played_map,
            starting_at=base_start + timedelta(hours=map_nr - 1),
            rounds_won_team_a=0,
            rounds_won_team_b=0,
            map_nr=map_nr,
        )


def extract_hltv_match_id(url: str) -> int | None:
    if not url:
        return None
    parsed = urlparse(str(url).strip())
    if parsed.netloc and parsed.netloc.lower() not in ('hltv.org', 'www.hltv.org'):
        return None
    match = HLTV_MATCH_URL_RE.search(parsed.path)
    if match:
        return int(match.group('id'))
    return None


def fetch_hltv_match(url: str) -> dict:
    match_id = extract_hltv_match_id(url)
    if not match_id:
        raise ValueError('Bitte einen gültigen HLTV-Match-Link verwenden.')

    canonical_url = f'https://www.hltv.org/matches/{match_id}/match'
    try:
        from curl_cffi import requests as cffi_requests
        from curl_cffi.requests.exceptions import RequestException as CurlRequestException
    except ImportError as exc:
        raise HLTVFetchError(
            'HLTV-Import benötigt curl_cffi. Bitte die Abhängigkeit in der '
            'Python-Umgebung des Servers installieren und den Dienst neu starten.'
        ) from exc
    try:
        response = cffi_requests.get(canonical_url, timeout=15, impersonate='chrome')
        if response.status_code == 403:
            raise HLTVFetchError(
                'HLTV hat die Anfrage mit HTTP 403 abgelehnt. '
                'Der Serverzugriff ist möglicherweise durch Cloudflare eingeschränkt.'
            )
        response.raise_for_status()
    except CurlRequestException as exc:
        raise HLTVFetchError(f'HLTV-Seite konnte nicht abgerufen werden: {exc}') from exc

    return parse_hltv_match(response.text, match_id)


def parse_hltv_match(html: str, match_id: int) -> dict:
    canonical_url = f'https://www.hltv.org/matches/{match_id}/match'
    soup = BeautifulSoup(html, 'html.parser')
    team_elements = [
        soup.select_one('.team1-gradient'),
        soup.select_one('.team2-gradient'),
    ]
    teams = []
    team_ids = []
    for team_element in team_elements:
        name = ''
        hltv_id = None
        if team_element:
            name_element = team_element.select_one('.teamName') or team_element.select_one('[class*="team"]')
            name = name_element.get_text(' ', strip=True) if name_element else ''
            team_link = team_element.select_one('a[href*="/team/"]')
            if team_link:
                team_match = re.search(r'/team/(?P<id>\d+)/', team_link.get('href', ''))
                if team_match:
                    hltv_id = int(team_match.group('id'))
        teams.append(name if hltv_id else None)
        team_ids.append(hltv_id)

    event_element = soup.select_one('.timeAndEvent .event a') or soup.select_one('.event.text-ellipsis') or soup.select_one('.eventName')
    event_name = event_element.get_text(' ', strip=True) if event_element else ''
    if not event_name:
        event_meta = soup.select_one('meta[property="og:description"]')
        event_name = event_meta.get('content', '').strip() if event_meta else ''
    if not event_name:
        event_name = f'HLTV Match {match_id}'

    event_time = soup.select_one('.timeAndEvent .time[data-unix]')
    time_element = event_time or soup.select_one('.time[data-unix]')
    started_at = None
    if time_element:
        try:
            unix = int(time_element.get('data-unix'))
            if unix > 10_000_000_000:
                unix /= 1000
            started_at = datetime.fromtimestamp(unix, tz=dt_timezone.utc)
        except (TypeError, ValueError, OverflowError):
            started_at = None
    countdown = soup.select_one('.timeAndEvent .countdown[data-time-countdown="LIVE"][data-unix]')
    scheduled_start_confirmed = bool(
        event_time and countdown and
        event_time.get('data-unix') == countdown.get('data-unix') and
        re.search(r'\d+\s*[dhms]\b', countdown.get_text(' ', strip=True), re.I)
    )

    bestof = 3
    format_element = soup.select_one('.best-of')
    format_text = format_element.get_text(' ', strip=True) if format_element else ''
    if not format_text:
        format_text = ' '.join(soup.stripped_strings)
    format_match = re.search(r'\b(?:BO|Best of)\s*(1|2|3|5)\b', format_text, re.I)
    if format_match:
        bestof = int(format_match.group(1))

    maps = []
    for index, holder in enumerate(soup.select('.mapholder'), start=1):
        if 'simulated-map' in holder.get('class', []):
            continue
        map_element = holder.select_one('.mapname')
        map_name = map_element.get_text(' ', strip=True) if map_element else ''
        if not map_name:
            minimap = holder.select_one('img.minimap')
            map_name = minimap.get('alt', '').strip() if minimap else ''
        if map_name and map_name.lower() not in ('tba', 'tbd'):
            maps.append({'name': map_name, 'map_nr': index})

    if not all(team_elements) or not any(teams):
        raise ValueError('Die Teams konnten auf der HLTV-Seite nicht gefunden werden.')

    return {
        'match_id': match_id,
        'url': canonical_url,
        'team_names': teams,
        'team_hltv_ids': team_ids,
        'event_name': event_name,
        'started_at': started_at,
        'scheduled_start_confirmed': scheduled_start_confirmed,
        'bestof': bestof,
        'maps': maps,
    }


def resolve_hltv_team(name: str, hltv_id: int | None) -> models.Team:
    aliases = HLTV_TEAM_NAME_ALIASES.get(hltv_id, ())
    if hltv_id:
        by_id = list(models.Team.objects.filter(hltv_id=hltv_id)[:2])
        if len(by_id) > 1:
            raise ValueError(f'Mehrere Teams haben die HLTV-ID {hltv_id}; bitte im Admin korrigieren.')
        if by_id:
            for alias in aliases:
                if models.Team.objects.filter(
                    Q(name__iexact=alias) | Q(name_long__iexact=alias) | Q(name_alt__iexact=alias)
                ).exclude(pk=by_id[0].pk).exists():
                    raise ValueError(
                        f'Die HLTV-ID {hltv_id} und der Teamname "{alias}" gehören zu '
                        'verschiedenen Teams; bitte im Admin korrigieren.'
                    )
            return by_id[0]

    names = (name, *aliases)
    name_query = Q()
    for candidate in names:
        name_query |= (
            Q(name__iexact=candidate) | Q(name_long__iexact=candidate) |
            Q(name_alt__iexact=candidate)
        )
    by_name = list(models.Team.objects.filter(name_query)[:2])
    if len(by_name) > 1:
        raise ValueError(f'Der Teamname "{name}" ist mehrdeutig; bitte im Admin korrigieren.')
    if by_name:
        team = by_name[0]
        if hltv_id and team.hltv_id and team.hltv_id != hltv_id:
            raise ValueError(
                f'Team "{name}" hat die HLTV-ID {team.hltv_id}, nicht {hltv_id}; '
                'bitte im Admin korrigieren.'
            )
        if hltv_id and not team.hltv_id:
            team.hltv_id = hltv_id
            team.save(update_fields=['hltv_id'])
        return team
    return models.Team.objects.create(name=name, hltv_id=hltv_id)


def create_match_from_hltv_url(url: str):
    return create_match_from_hltv_data(fetch_hltv_match(url))


def get_hltv_lineup(name, hltv_id, game, started_at):
    team = resolve_hltv_team(name, hltv_id)
    game_lineups = team.lineup_set.filter(game=game)
    lineup = game_lineups.active_lineups(ref_dt=started_at).first() if started_at else None
    if not lineup:
        lineup = game_lineups.filter(is_active=True).first()
    if not lineup:
        lineup = models.Lineup.objects.create(
            team=team, game=game, active_from=started_at or timezone.now(), is_active=True,
        )
    return lineup


@transaction.atomic
def update_hltv_match(match, data, claimed_match_start_at):
    match = models.Match.objects.select_for_update().get(pk=match.pk)
    now = timezone.now()
    if (not match.enable_hltv or match.cancelled or not match.first_map_at or
            match.first_map_at <= now - timedelta(minutes=30)):
        return
    if str(data['match_id']) != match.hltv_match_id:
        raise ValueError('Die HLTV-Match-ID stimmt nicht mehr mit dem Match überein.')
    maps = list(match.matchmap_set.select_for_update())
    if any(
        mmap.rounds_won_team_a or mmap.rounds_won_team_b or mmap.unplayed or mmap.cancelled
        for mmap in maps
    ):
        return
    new_start = data['started_at']
    if (new_start and new_start > now and claimed_match_start_at and
            match.first_map_at == claimed_match_start_at and new_start != match.first_map_at):
        if not data['scheduled_start_confirmed']:
            raise ValueError('Die verschobene HLTV-Startzeit konnte nicht als bevorstehend bestätigt werden.')
        if maps and min(mmap.starting_at for mmap in maps) != match.first_map_at:
            raise ValueError('Die Match-Startzeit stimmt nicht mit der ersten Map überein.')
        delta = new_start - match.first_map_at
        match.matchmap_set.update(starting_at=F('starting_at') + delta)
        match.first_map_at = new_start
        match.save(update_fields=['first_map_at'])
    if match.first_map_at <= now:
        return
    if bool(match.lineup_a_id) == bool(match.lineup_b_id):
        return
    existing = match.lineup_a or match.lineup_b
    team_ids = data['team_hltv_ids']
    if not existing.team.hltv_id or team_ids.count(existing.team.hltv_id) != 1:
        raise ValueError('Das vorhandene Team stimmt nicht eindeutig mit HLTV überein.')
    other_index = 1 - team_ids.index(existing.team.hltv_id)
    if not team_ids[other_index] or not data['team_names'][other_index]:
        return
    if not existing.game:
        raise ValueError('Das vorhandene Lineup hat kein Game; Gegner bitte manuell zuordnen.')
    other = get_hltv_lineup(
        data['team_names'][other_index], team_ids[other_index], existing.game, match.first_map_at,
    )
    if other.team_id == existing.team_id:
        raise ValueError('Beide HLTV-Teams wurden demselben Team zugeordnet.')
    field = 'lineup_b' if match.lineup_a_id else 'lineup_a'
    setattr(match, field, other)
    match.save(update_fields=[field])


@transaction.atomic
def create_match_from_hltv_data(data: dict):
    existing = models.Match.objects.filter(hltv_match_id=str(data['match_id'])).first()
    if existing:
        models.ExternalLink.objects.get_or_create(
            match=existing,
            url=data['url'],
            defaults={'link_type': 'hltv_match', 'title': 'HLTV'},
        )
        if existing.lineup_b and existing.lineup_b.team.hltv_id in HLTV_BIG_TEAM_IDS:
            existing.lineup_a, existing.lineup_b = existing.lineup_b, existing.lineup_a
            existing.save(update_fields=['lineup_a', 'lineup_b'])
        ensure_match_maps(existing, data['bestof'], data['started_at'], data['maps'])
        return existing, False

    game = models.Game.objects.filter(slug='cs').first()
    if not game:
        game = models.Game.objects.filter(name__iexact='Counter-Strike').first()
    if not game:
        game = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='counter-strike')

    tournament, _ = models.Tournament.objects.get_or_create(
        name=data['event_name'],
        defaults={'name_hltv': data['event_name']},
    )
    if not tournament.name_hltv:
        tournament.name_hltv = data['event_name']
        tournament.save(update_fields=['name_hltv'])

    started_at = data['started_at']
    lineups = []
    for name, hltv_id in zip(data['team_names'], data['team_hltv_ids']):
        if not hltv_id:
            lineups.append(None)
            continue
        lineup = get_hltv_lineup(name, hltv_id, game, started_at)
        if any(previous and previous.team_id == lineup.team_id for previous in lineups):
            raise ValueError(f'Beide HLTV-Teams wurden dem Team "{lineup.team.name}" zugeordnet.')
        lineups.append(lineup)

    lineups = put_big_team_first(lineups)

    match = models.Match.objects.create(
        tournament=tournament,
        lineup_a=lineups[0],
        lineup_b=lineups[1],
        bestof=data['bestof'],
        first_map_at=started_at,
        hltv_match_id=str(data['match_id']),
    )
    models.ExternalLink.objects.create(
        match=match,
        link_type='hltv_match',
        title='HLTV',
        url=data['url'],
    )
    ensure_match_maps(match, data['bestof'], started_at, data['maps'])
    return match, True


def get_hltv_team_name_from_id(hltv_id: int):
    """
    Parsing title-tag

        <title>pro100 team overview | HLTV.org</title>

    :param hltv_id:
    :return:
    """
    url = f'https://www.hltv.org/team/{hltv_id}/team'
    response = requests.get(url=url)
    soup = BeautifulSoup(response.text, "html.parser")
    title_tag = soup.select('title')[0]
    team_name = title_tag.text.split('team overview')[0].strip()
    return team_name


def get_hltv_id_from_team_name(team_mdl: models.Team, return_team_json=False):
    db_names = []
    if team_mdl:
        db_names.append(team_mdl.name)
        if team_mdl.name_long:
            db_names.append(team_mdl.name_long)
        if team_mdl.name_alt:
            db_names.append(team_mdl.name_alt)
    db_names_lower = [n.lower() for n in db_names]
    for name in db_names:
        url = f'https://www.hltv.org/search?term={name}'
        response = requests.get(url=url)
        response_json = response.json()
        teams = response_json[0].get("teams")
        for team in teams:
            hltv_name = team['name']
            print(f"[get_hltv_id_from_team_name] checking if hltv_name={hltv_name} in db_names={db_names}")
            if hltv_name in db_names:
                if return_team_json:
                    return team
                return team['id']
            if hltv_name.lower() in db_names_lower:
                if return_team_json:
                    return team
                return team['id']



def build_players(team_mdl: models.Team):
    """
    Player-Dict:
    {
        'firstName': 'Semyon',
        'nickName': 'kinqie',
        'lastName': 'Lisitsyn',
        'flagUrl': 'https://static.hltv.org/images/bigflags/30x20/RU.gif',
        'location': '/player/3459/kinqie'
    }
    :param team_mdl:
    :return:
    """
    current_lineup = team_mdl.lineup_set.active_lineups().first()
    if team_mdl.hltv_id:
        team_dict = get_hltv_id_from_team_name(team_mdl=team_mdl, return_team_json=True)
        if not team_dict:
            return
        players = team_dict.get('players', [])

        if len(players) == 5:
            player_instances = []
            players_created = []
            for player_data in players:
                first_name = player_data.get('firstName')
                last_name = player_data.get('lastName')
                ingame_name = player_data.get('nickName')
                hltv_id_url = player_data.get('location')
                hltv_id = int(hltv_id_url.split("/")[2])
                player, player_created = models.Player.objects.get_or_create(
                    ingame_name=ingame_name,
                    defaults={
                        'first_name': first_name,
                        'last_name': last_name,
                        'hltv_id': hltv_id
                    }
                )
                player_instances.append(player)
                if player_created:
                    players_created.append(player)

            print("player_instances", player_instances)
            print("players_created", players_created)

            player_instances_ids = [o.pk for o in player_instances]

            existing_lineup_players = current_lineup.lineupplayer_set.filter(
                player__id__in=player_instances_ids
            )
            print("existing_lineup_players", existing_lineup_players)
            if existing_lineup_players.count() == 0:
                for player in player_instances:
                    lu_player = models.LineupPlayer(
                        player=player,
                        lineup=current_lineup
                    )
                    lu_player.save()
            elif 0 < existing_lineup_players.count() < 5:
                print("Maybe create new Lineup now!!!")
                moved_out_lps = current_lineup.lineupplayer_set.exclude(
                    player__id__in=player_instances_ids
                )
                for mo_lp in moved_out_lps:
                    print(f" - Player {mo_lp.player} left the Lineup")



DEBUGGING = False
if DEBUGGING:
    import logging

    logger = logging.getLogger('websockets')
    logger.setLevel(logging.DEBUG)
    logger.addHandler(logging.StreamHandler())


async def get_hlvt_score(match_id: int = 2338003):
    uri = "wss://scorebot-secure.hltv.org/socket.io/?EIO=3&transport=websocket"
    # ws_data = ["readyForMatch", {'token': "", 'listID': "2338003"}]
    # ws_data2 = ["readyForMatch", {'token': "", 'listIds': [2338003]}]
    # ws_str = '61:42["readyForMatch","{\"token\":\"\",\"listId\":\"2338003\"}"]'
    ws_str2 = '61:42["readyForMatch","{\\"token\\":\\"\\",\\"listID\\":\\"' + str(match_id) + '"\\}"]'
    ws_str2 = '61:42["readyForScores","{\\"token\\":\\"\\",\\"listIds\\":[' + str(match_id) + ']}"]'
    results = {}
    try:
        async with websockets.connect(uri, open_timeout=5) as websocket:
            ret = await websocket.recv()
            if DEBUGGING:
                print(1, ret)
            ret = await websocket.recv()
            if DEBUGGING:
                print(2, ret)
            if DEBUGGING:
                print(4, "Sending ", ws_str2)
            s = await websocket.send(ws_str2)
            if DEBUGGING:
                print(5, "Send", s)
                print("Waiting for data")
            ret = await asyncio.wait_for(websocket.recv(), timeout=1)
            if ret.startswith("42["):
                ret = ret.replace("42[", "[")
                results = json.loads(ret)
    except (OSError, asyncio.TimeoutError, websockets.exceptions.WebSocketException):
        logger.warning("HLTV score service unavailable for match %s", match_id)

    return results


def convert_to_score(json_result_list: list = [], map_nr: int = 1):
    try:
        return json_result_list[1]['mapScores'][str(map_nr)]['scores']
    except (IndexError, KeyError) as e:
        return None


def get_map_name(json_result_list: list = [], map_nr: int = 1):
    try:
        return json_result_list[1]['mapScores'][str(map_nr)]['map']
    except (IndexError, KeyError) as e:
        return None


if __name__ == '__main__':
    r = asyncio.get_event_loop().run_until_complete(get_hlvt_score(2337996))
    if not DEBUGGING:
        print("Map #1", convert_to_score(r, map_nr=1))
        print("Map #2", convert_to_score(r, map_nr=2))
        print("Map #3", convert_to_score(r, map_nr=3))
    else:
        print("HLTV-Score", r)
