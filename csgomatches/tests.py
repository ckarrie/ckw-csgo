from django.test import TestCase, Client, override_settings
from django.utils import timezone
from django.urls import reverse
from django.contrib.auth.models import User

from . import models


class GameModelTest(TestCase):
    """Test cases for the Game model"""

    def setUp(self):
        self.game = models.Game.objects.create(
            name="Counter-Strike",
            name_short="cs",
            slug="cs"
        )

    def test_game_creation(self):
        """Test that a game can be created"""
        self.assertEqual(self.game.name, "Counter-Strike")
        self.assertEqual(self.game.name_short, "cs")
        self.assertEqual(self.game.slug, "cs")

    def test_game_str(self):
        """Test the string representation of a game"""
        self.assertEqual(str(self.game), "Counter-Strike")


class TeamModelTest(TestCase):
    """Test cases for the Team model"""

    def setUp(self):
        self.team = models.Team.objects.create(
            name="BIG",
            name_long="BIG Clan",
            hltv_id=3991,
        )

    def test_team_creation(self):
        """Test that a team can be created"""
        self.assertEqual(self.team.name, "BIG")
        self.assertEqual(self.team.name_long, "BIG Clan")
        self.assertEqual(self.team.hltv_id, 3991)

    def test_team_str(self):
        """Test the string representation of a team"""
        self.assertEqual(str(self.team), "BIG")

    def test_team_with_alt_name(self):
        """Test team with alternative name"""
        team = models.Team.objects.create(
            name="FaZe",
            name_alt="FaZe Clan"
        )
        self.assertEqual(team.name_alt, "FaZe Clan")


class TournamentModelTest(TestCase):
    """Test cases for the Tournament model"""

    def setUp(self):
        self.tournament = models.Tournament.objects.create(
            name="ESL Pro League",
        )

    def test_tournament_creation(self):
        """Test that a tournament can be created"""
        self.assertEqual(self.tournament.name, "ESL Pro League")

    def test_tournament_str(self):
        """Test the string representation of a tournament"""
        self.assertEqual(str(self.tournament), "ESL Pro League")


class MatchModelTest(TestCase):
    """Test cases for the Match model"""

    def setUp(self):
        self.game = models.Game.objects.create(
            name="Counter-Strike",
            name_short="cs",
            slug="counter-strike"
        )
        self.team_a = models.Team.objects.create(name="Team A")
        self.team_b = models.Team.objects.create(name="Team B")
        self.tournament = models.Tournament.objects.create(
            name="Test Tournament",
        )

        self.lineup_a = models.Lineup.objects.create(
            team=self.team_a,
            game=self.game,
            active_from=timezone.now() - timezone.timedelta(days=1)
        )
        self.lineup_b = models.Lineup.objects.create(
            team=self.team_b,
            game=self.game,
            active_from=timezone.now() - timezone.timedelta(days=1)
        )

        self.match = models.Match.objects.create(
            lineup_a=self.lineup_a,
            lineup_b=self.lineup_b,
            tournament=self.tournament,
            first_map_at=timezone.now() + timezone.timedelta(hours=1),
            slug="test-match",
            bestof=3,
        )

    def test_match_creation(self):
        """Test that a match can be created"""
        self.assertEqual(self.match.lineup_a, self.lineup_a)
        self.assertEqual(self.match.lineup_b, self.lineup_b)
        self.assertEqual(self.match.tournament, self.tournament)

    def test_match_str(self):
        """Test the string representation of a match"""
        expected = f"{self.team_a.name} vs {self.team_b.name}"
        self.assertEqual(str(self.match), expected)

    def test_match_cancelled(self):
        """Test match cancellation"""
        self.assertFalse(self.match.cancelled)
        self.match.cancelled = True
        self.match.save()
        self.assertTrue(self.match.cancelled)


class MatchMapModelTest(TestCase):
    """Test cases for the MatchMap model"""

    def setUp(self):
        self.game = models.Game.objects.create(
            name="Counter-Strike",
            name_short="cs",
            slug="counter-strike"
        )
        self.team_a = models.Team.objects.create(name="Team A")
        self.team_b = models.Team.objects.create(name="Team B")
        self.tournament = models.Tournament.objects.create(
            name="Test Tournament",
        )
        self.map_obj = models.Map.objects.create(
            name="Mirage",
            cs_name="mirage"
        )

        self.lineup_a = models.Lineup.objects.create(
            team=self.team_a,
            game=self.game,
            active_from=timezone.now()
        )
        self.lineup_b = models.Lineup.objects.create(
            team=self.team_b,
            game=self.game,
            active_from=timezone.now()
        )

        self.match = models.Match.objects.create(
            lineup_a=self.lineup_a,
            lineup_b=self.lineup_b,
            tournament=self.tournament,
            first_map_at=timezone.now() + timezone.timedelta(hours=1),
            slug="test-match",
            bestof=3,
        )

        self.match_map = models.MatchMap.objects.create(
            match=self.match,
            played_map=self.map_obj,
            starting_at=timezone.now(),
            rounds_won_team_a=13,
            rounds_won_team_b=10
        )

    def test_match_map_creation(self):
        """Test that a match map can be created"""
        self.assertEqual(self.match_map.match, self.match)
        self.assertEqual(self.match_map.played_map, self.map_obj)
        self.assertEqual(self.match_map.rounds_won_team_a, 13)
        self.assertEqual(self.match_map.rounds_won_team_b, 10)

    def test_match_map_winner(self):
        """Test determining the winner of a match map"""
        # Team A wins 13-10
        self.assertEqual(self.match_map.rounds_won_team_a, 13)
        self.assertGreater(self.match_map.rounds_won_team_a, self.match_map.rounds_won_team_b)



# class IndexViewTest(TestCase):
#     """Test cases for the IndexView"""
#
#     def setUp(self):
#         self.client = Client()
#         self.game = models.Game.objects.create(
#             name="Counter-Strike",
#             name_short="cs",
#             slug="counter-strike"
#         )
#         self.team_a = models.Team.objects.create(name="Team A")
#         self.team_b = models.Team.objects.create(name="Team B")
#         self.tournament = models.Tournament.objects.create(
#             name="Test Tournament",
#         )
#
#         self.lineup_a = models.Lineup.objects.create(
#             team=self.team_a,
#             game=self.game,
#             active_from=timezone.now() - timezone.timedelta(days=1)
#         )
#         self.lineup_b = models.Lineup.objects.create(
#             team=self.team_b,
#             game=self.game,
#             active_from=timezone.now() - timezone.timedelta(days=1) 
#         )
#
#     def test_index_view_renders(self):
#         """Test that the index view renders successfully"""
#         response = self.client.get(reverse('csgomatches:match_upcoming'))
#         self.assertEqual(response.status_code, 200)
#
#     def test_index_view_uses_correct_template(self):
#         """Test that the index view uses the correct template"""
#         response = self.client.get(reverse('csgomatches:match_upcoming'))
#         self.assertTemplateUsed(response, 'csgomatches/match_list.html')
#
#     def test_index_view_displays_future_matches(self):
#         """Test that future matches are displayed"""
#         future_match = models.Match.objects.create(
#             lineup_a=self.lineup_a,
#             lineup_b=self.lineup_b,
#             tournament=self.tournament,
#             first_map_at=timezone.now() + timezone.timedelta(hours=1),
#             slug="future-match",
#             bestof=3,
#         )
#
#         response = self.client.get(reverse('csgomatches:match_upcoming'))
#         self.assertContains(response, "Team A")
#         self.assertContains(response, "Team B")
#
#     def test_index_view_does_not_display_old_matches(self):
#         """Test that matches older than 6 hours are not displayed"""
#         old_match = models.Match.objects.create(
#             lineup_a=self.lineup_a,
#             lineup_b=self.lineup_b,
#             tournament=self.tournament,
#             first_map_at=timezone.now() - timezone.timedelta(hours=12),
#             slug="old-match",
#             bestof=3,
#         )
#
#         response = self.client.get(reverse('csgomatches:match_upcoming'))
#         # The old match should not be in the context
#         self.assertEqual(response.status_code, 200)


@override_settings(ROOT_URLCONF='csgomatches.urls')
class MatchStreamsApiTest(TestCase):
    def setUp(self):
        game = models.Game.objects.create(name="Counter-Strike", name_short="cs", slug="counter-strike")
        lineup_a = models.Lineup.objects.create(
            team=models.Team.objects.create(name="BIG"), game=game,
            active_from=timezone.now() - timezone.timedelta(days=1),
        )
        lineup_b = models.Lineup.objects.create(
            team=models.Team.objects.create(name="Eyeballers"), game=game,
            active_from=timezone.now() - timezone.timedelta(days=1),
        )
        self.match = models.Match.objects.create(
            lineup_a=lineup_a, lineup_b=lineup_b,
            tournament=models.Tournament.objects.create(name="ROG Journey"),
            first_map_at=timezone.now() + timezone.timedelta(hours=1),
            slug="big-vs-eyeballers", bestof=3,
        )
        models.ExternalLink.objects.create(
            match=self.match, link_type='twitch_cast', url='https://twitch.tv/RedCS', title='red', link_flag='de',
        )
        models.ExternalLink.objects.create(
            match=self.match, link_type='hltv_match', url='https://www.hltv.org/matches/1/match', title='HLTV',
        )
        User.objects.create_superuser('proxy', 'proxy@example.com', 'secret')
        self.url = reverse('match_streams-detail', kwargs={'pk': self.match.pk})

    def _put(self, payload, **auth):
        return self.client.put(self.url, data=payload, content_type='application/json', **auth)

    def _basic_auth(self):
        import base64
        return {'HTTP_AUTHORIZATION': 'Basic ' + base64.b64encode(b'proxy:secret').decode()}

    def test_match_api_lists_only_cast_links_as_streams(self):
        response = self.client.get(reverse('match_all-detail', kwargs={'pk': self.match.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [(s['platform'], s['channel_name'], s['flag'], s['title']) for s in response.json()['streams']],
            [('twitch', 'redcs', 'de', 'red')],
        )

    def test_update_adds_new_casts_and_skips_known_urls(self):
        response = self._put({'streams': [
            {'url': 'https://www.twitch.tv/redcs', 'country': 'de', 'title': 'red'},
            {'url': 'https://www.twitch.tv/ZonixxCS', 'country': 'de', 'title': 'zonixx'},
            {'url': 'https://kick.com/rog_journey', 'country': 'world', 'title': 'JOURNEY'},
        ]}, **self._basic_auth())

        self.assertEqual(response.status_code, 200)
        streams = {(s['url'], s['flag'], s['title']) for s in response.json()['streams']}
        self.assertEqual(streams, {
            ('https://twitch.tv/RedCS', 'de', 'red'),
            ('https://www.twitch.tv/zonixxcs', 'de', 'zonixx'),
            ('https://kick.com/rog_journey', 'nasa-of-the-earth', 'JOURNEY'),
        })

    def test_update_requires_admin_basic_auth(self):
        response = self._put({'streams': [{'url': 'https://www.twitch.tv/zonixxcs'}]})

        self.assertIn(response.status_code, (401, 403))
        self.assertEqual(self.match.externallink_set.filter(link_type='twitch_cast').count(), 1)


class HLTVMatchImportTest(TestCase):
    def test_parser_imports_known_team_without_placeholder_opponent(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data, parse_hltv_match

        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><img src="/dynamic-svg/teamplaceholder">'
            '<div class="teamName">Inner Circle/B8 winner</div></div>'
            '<div class="timeAndEvent"><div class="time" data-unix="1797789600000"></div>'
            '<div class="event"><a>Digital Crusade</a></div></div>'
            '<div class="best-of">Best of 3</div>'
        )
        data = parse_hltv_match(html, 2401204)
        self.assertEqual(data['team_names'], ['HEROIC', None])
        self.assertEqual(data['team_hltv_ids'], [7175, None])
        match, created = create_match_from_hltv_data(data)
        self.assertTrue(created)
        self.assertEqual(match.lineup_a.team.hltv_id, 7175)
        self.assertIsNone(match.lineup_b)
        self.assertFalse(models.Team.objects.filter(name='Inner Circle/B8 winner').exists())

        reversed_data = {**data, 'match_id': 2401205, 'url': 'https://www.hltv.org/matches/2401205/match',
                         'team_names': [None, 'HEROIC'], 'team_hltv_ids': [None, 7175]}
        other, _ = create_match_from_hltv_data(reversed_data)
        self.assertEqual(other.lineup_a.team.hltv_id, 7175)
        self.assertIsNone(other.lineup_b)

    def test_import_uses_counter_strike_lineup_and_known_nexus_alias(self):
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_url

        cs = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        rocket = models.Game.objects.create(name='Rocket League', name_short='rl', slug='rl')
        big = models.Team.objects.create(name='BIG', hltv_id=7532)
        nexus = models.Team.objects.create(name='Nexus Gaming')
        now = timezone.now()
        cs_big = models.Lineup.objects.create(team=big, game=cs, active_from=now - timezone.timedelta(days=10))
        rocket_big = models.Lineup.objects.create(team=big, game=rocket, active_from=now - timezone.timedelta(days=1))
        cs_nexus = models.Lineup.objects.create(team=nexus, game=cs, active_from=now - timezone.timedelta(days=10))
        data = {
            'match_id': 123, 'url': 'https://www.hltv.org/matches/123/match',
            'team_names': ['BIG', 'Nexus'], 'team_hltv_ids': [7532, 7187],
            'event_name': 'Test', 'started_at': now, 'bestof': 1, 'maps': [],
        }
        with patch('csgomatches.utils.scrapers.hltv.fetch_hltv_match', return_value=data):
            match, _ = create_match_from_hltv_url(data['url'])

        self.assertEqual(match.lineup_a, cs_big)
        self.assertEqual(match.lineup_b, cs_nexus)
        nexus.refresh_from_db()
        rocket_big.refresh_from_db()
        self.assertEqual(nexus.hltv_id, 7187)
        self.assertTrue(rocket_big.is_active)
        self.assertEqual(models.Team.objects.count(), 2)

    def test_import_creates_cs_lineup_without_disabling_other_games(self):
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_url

        cs = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        rocket = models.Game.objects.create(name='Rocket League', name_short='rl', slug='rl')
        big = models.Team.objects.create(name='BIG', hltv_id=7532)
        now = timezone.now()
        rocket_lineup = models.Lineup.objects.create(
            team=big, game=rocket, active_from=now - timezone.timedelta(days=1),
        )
        data = {
            'match_id': 123, 'url': 'https://www.hltv.org/matches/123/match',
            'team_names': ['BIG', 'Opponent'], 'team_hltv_ids': [7532, 42],
            'event_name': 'Test', 'started_at': now, 'bestof': 1, 'maps': [],
        }
        with patch('csgomatches.utils.scrapers.hltv.fetch_hltv_match', return_value=data):
            match, _ = create_match_from_hltv_url(data['url'])
        rocket_lineup.refresh_from_db()
        self.assertEqual(match.lineup_a.game, cs)
        self.assertTrue(rocket_lineup.is_active)

    def test_nexus_alias_is_limited_to_its_hltv_id_and_rejects_ambiguity(self):
        from csgomatches.utils.scrapers.hltv import resolve_hltv_team

        models.Team.objects.create(name='Nexus Gaming')
        other = resolve_hltv_team('Nexus', 999)
        self.assertEqual(other.name, 'Nexus')
        self.assertEqual(other.hltv_id, 999)
        with self.assertRaisesMessage(ValueError, 'mehrdeutig'):
            resolve_hltv_team('Nexus', 7187)

    def test_existing_nexus_duplicate_requires_manual_id_correction(self):
        from csgomatches.utils.scrapers.hltv import resolve_hltv_team

        duplicate = models.Team.objects.create(name='Nexus', hltv_id=7187)
        nexus = models.Team.objects.create(name='Nexus Gaming')
        with self.assertRaisesMessage(ValueError, 'verschiedenen Teams'):
            resolve_hltv_team('Nexus', 7187)
        duplicate.hltv_id = None
        duplicate.save()
        nexus.hltv_id = 7187
        nexus.save()
        self.assertEqual(resolve_hltv_team('Nexus', 7187), nexus)

    def test_lineup_activity_remains_scoped_to_same_game(self):
        cs = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        rocket = models.Game.objects.create(name='Rocket League', name_short='rl', slug='rl')
        team = models.Team.objects.create(name='BIG')
        now = timezone.now()
        old_cs = models.Lineup.objects.create(team=team, game=cs, active_from=now - timezone.timedelta(days=3))
        rocket_lineup = models.Lineup.objects.create(team=team, game=rocket, active_from=now - timezone.timedelta(days=2))
        new_cs = models.Lineup.objects.create(team=team, game=cs, active_from=now - timezone.timedelta(days=1))
        old_cs.refresh_from_db()
        rocket_lineup.refresh_from_db()
        self.assertFalse(old_cs.is_active)
        self.assertTrue(new_cs.is_active)
        self.assertTrue(rocket_lineup.is_active)
        self.assertEqual(old_cs.get_next_lineup(), new_cs)
        self.assertIsNone(rocket_lineup.get_next_lineup())

    def test_missing_curl_cffi_does_not_silently_use_requests(self):
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import HLTVFetchError, fetch_hltv_match

        with patch.dict('sys.modules', {'curl_cffi': None}), \
                patch('csgomatches.utils.scrapers.hltv.requests.get') as fallback:
            with self.assertRaisesMessage(HLTVFetchError, 'benötigt curl_cffi'):
                fetch_hltv_match('https://www.hltv.org/matches/123/match')
        fallback.assert_not_called()

    def test_hltv_403_is_reported_without_claiming_a_cause(self):
        from unittest.mock import Mock, patch
        from csgomatches.utils.scrapers.hltv import HLTVFetchError, fetch_hltv_match

        response = Mock(status_code=403)
        with patch('curl_cffi.requests.get', return_value=response):
            with self.assertRaisesMessage(HLTVFetchError, 'HTTP 403'):
                fetch_hltv_match('https://www.hltv.org/matches/123/match')

    def test_hltv_network_error_is_reported(self):
        from unittest.mock import patch
        from curl_cffi.requests.exceptions import RequestException
        from csgomatches.utils.scrapers.hltv import HLTVFetchError, fetch_hltv_match

        with patch('curl_cffi.requests.get', side_effect=RequestException('timeout')):
            with self.assertRaisesMessage(HLTVFetchError, 'timeout'):
                fetch_hltv_match('https://www.hltv.org/matches/123/match')

    def test_import_reuses_teams_by_id_and_alternative_name(self):
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_url

        game = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        big = models.Team.objects.create(name='BIG Clan', hltv_id=7532)
        impostor = models.Team.objects.create(name='BIG')
        opponent = models.Team.objects.create(name='Opponent', name_alt='Nexus')
        wrong_lineup = models.Lineup.objects.create(
            team=impostor, game=game, active_from=timezone.now() - timezone.timedelta(days=1),
        )
        opponent_lineup = models.Lineup.objects.create(
            team=opponent, game=game, active_from=timezone.now() - timezone.timedelta(days=1),
        )
        data = {
            'match_id': 123, 'url': 'https://www.hltv.org/matches/123/match',
            'team_names': ['BIG', 'nexus'], 'team_hltv_ids': [7532, 7187],
            'event_name': 'Test', 'started_at': timezone.now(), 'bestof': 1, 'maps': [],
        }
        with patch('csgomatches.utils.scrapers.hltv.fetch_hltv_match', return_value=data):
            match, _ = create_match_from_hltv_url(data['url'])

        self.assertEqual(match.lineup_a.team, big)
        self.assertNotEqual(match.lineup_a, wrong_lineup)
        self.assertEqual(match.lineup_b, opponent_lineup)
        opponent.refresh_from_db()
        self.assertEqual(opponent.hltv_id, 7187)
        self.assertEqual(models.Team.objects.count(), 3)

    def test_import_rejects_conflicting_or_ambiguous_team_names_without_partial_changes(self):
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_url

        team = models.Team.objects.create(name='Nexus', hltv_id=999)
        data = {
            'match_id': 123, 'url': 'https://www.hltv.org/matches/123/match',
            'team_names': ['BIG', 'Nexus'], 'team_hltv_ids': [7532, 7187],
            'event_name': 'Test', 'started_at': timezone.now(), 'bestof': 1, 'maps': [],
        }
        with patch('csgomatches.utils.scrapers.hltv.fetch_hltv_match', return_value=data):
            with self.assertRaisesMessage(ValueError, 'Nexus'):
                create_match_from_hltv_url(data['url'])
            self.assertEqual(models.Team.objects.count(), 1)
            self.assertFalse(models.Match.objects.exists())

            team.hltv_id = None
            team.save()
            models.Team.objects.create(name='Another', name_alt='Nexus')
            with self.assertRaisesMessage(ValueError, 'Nexus'):
                create_match_from_hltv_url(data['url'])
            self.assertEqual(models.Team.objects.count(), 2)
            self.assertFalse(models.Match.objects.exists())

    def test_team_matching_without_id_and_duplicate_ids(self):
        from csgomatches.utils.scrapers.hltv import resolve_hltv_team

        team = models.Team.objects.create(name='BIG', name_long='Berlin International Gaming')
        self.assertEqual(resolve_hltv_team('berlin international gaming', None), team)
        first = models.Team.objects.create(name='One', hltv_id=42)
        models.Team.objects.create(name='Two', hltv_id=42)
        with self.assertRaisesMessage(ValueError, '42'):
            resolve_hltv_team(first.name, 42)

    def test_match_maps_follow_bestof_and_are_one_hour_apart(self):
        from csgomatches.utils.scrapers.hltv import ensure_match_maps

        game = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        team_a = models.Team.objects.create(name='BIG', hltv_id=7532)
        team_b = models.Team.objects.create(name='Enemy')
        lineup_a = models.Lineup.objects.create(team=team_a, game=game, active_from=timezone.now())
        lineup_b = models.Lineup.objects.create(team=team_b, game=game, active_from=timezone.now())
        tournament = models.Tournament.objects.create(name='Test')
        started_at = timezone.now()
        bo1 = models.Match.objects.create(
            lineup_a=lineup_a, lineup_b=lineup_b, tournament=tournament,
            bestof=1, first_map_at=started_at,
        )
        ensure_match_maps(bo1, 1, started_at)

        self.assertEqual(bo1.matchmap_set.count(), 1)
        bo3 = models.Match.objects.create(
            lineup_a=lineup_a, lineup_b=lineup_b, tournament=tournament,
            bestof=3, first_map_at=started_at,
        )
        ensure_match_maps(bo3, 3, started_at)

        self.assertEqual(bo3.matchmap_set.count(), 3)
        map_starts = list(
            bo3.matchmap_set.order_by('map_nr').values_list('starting_at', flat=True)
        )
        self.assertEqual(
            [(map_starts[index + 1] - map_starts[index]).total_seconds() for index in range(2)],
            [3600, 3600],
        )

    def test_put_big_team_first_uses_configured_hltv_team_ids(self):
        from csgomatches.utils.scrapers.hltv import HLTV_BIG_TEAM_IDS, put_big_team_first

        big = models.Team.objects.create(name='BIG', hltv_id=7532)
        academy = models.Team.objects.create(name='BIG Academy', hltv_id=10254)
        equipa = models.Team.objects.create(name='BIG Equipa', hltv_id=11718)
        enemy = models.Team.objects.create(name='Enemy')
        game = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        big_lineup = models.Lineup.objects.create(team=big, game=game, active_from=timezone.now())
        academy_lineup = models.Lineup.objects.create(team=academy, game=game, active_from=timezone.now())
        equipa_lineup = models.Lineup.objects.create(team=equipa, game=game, active_from=timezone.now())
        enemy_lineup = models.Lineup.objects.create(team=enemy, game=game, active_from=timezone.now())

        self.assertEqual(HLTV_BIG_TEAM_IDS, {7532, 10254, 11718})
        self.assertEqual(
            put_big_team_first([enemy_lineup, big_lineup]),
            [big_lineup, enemy_lineup],
        )
        self.assertEqual(
            put_big_team_first([enemy_lineup, academy_lineup]),
            [academy_lineup, enemy_lineup],
        )
        self.assertEqual(
            put_big_team_first([enemy_lineup, equipa_lineup]),
            [equipa_lineup, enemy_lineup],
        )

    def test_extract_hltv_match_id_accepts_only_match_urls(self):
        from csgomatches.utils.scrapers.hltv import extract_hltv_match_id

        self.assertEqual(
            extract_hltv_match_id('https://www.hltv.org/matches/2391234/big-vs-faze'),
            2391234,
        )
        self.assertIsNone(extract_hltv_match_id('https://example.com/matches/2391234/match'))
        self.assertIsNone(extract_hltv_match_id('https://www.hltv.org/team/7532/big'))

    def test_create_match_from_hltv_url_creates_related_objects_once(self):
        from datetime import datetime, timezone as dt_timezone
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_url

        data = {
            'match_id': 2391234,
            'url': 'https://www.hltv.org/matches/2391234/match',
            'team_names': ['BIG', 'FaZe'],
            'team_hltv_ids': [7532, 6667],
            'event_name': 'IEM Test',
            'started_at': datetime(2026, 12, 10, 18, 0, tzinfo=dt_timezone.utc),
            'bestof': 3,
            'maps': [
                {'name': 'Mirage', 'map_nr': 1},
                {'name': 'Inferno', 'map_nr': 2},
                {'name': 'Nuke', 'map_nr': 3},
            ],
        }
        with patch('csgomatches.utils.scrapers.hltv.fetch_hltv_match', return_value=data):
            match, created = create_match_from_hltv_url(data['url'])
            link = match.externallink_set.get(link_type='hltv_match')
            self.assertEqual(link.title, 'HLTV')
            link.title = 'Bestehender Titel'
            link.save(update_fields=['title'])
            existing, created_again = create_match_from_hltv_url(data['url'])
            link.refresh_from_db()
            self.assertEqual(link.title, 'Bestehender Titel')
            link.delete()
            create_match_from_hltv_url(data['url'])
            self.assertEqual(match.externallink_set.get(link_type='hltv_match').title, 'HLTV')

        self.assertTrue(created)
        self.assertFalse(created_again)
        self.assertEqual(existing.pk, match.pk)
        self.assertEqual(match.hltv_match_id, '2391234')
        self.assertEqual(match.lineup_a.team.name, 'BIG')
        self.assertEqual(match.lineup_b.team.name, 'FaZe')
        self.assertEqual(match.matchmap_set.count(), 3)
        self.assertEqual(match.externallink_set.filter(link_type='hltv_match').count(), 1)


@override_settings(ROOT_URLCONF='csgomatches.urls')
class MatchAdminGameFilterTest(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser('admin', 'admin@example.com', 'test-password'))
        self.cs = models.Game.objects.create(name='Counter-Strike', name_short='cs', slug='cs')
        self.rl = models.Game.objects.create(name='Rocket League', name_short='rl', slug='rl')
        team = models.Team.objects.create(name='BIG')
        now = timezone.now()
        self.cs_lineup = models.Lineup.objects.create(team=team, game=self.cs, active_from=now)
        self.rl_lineup = models.Lineup.objects.create(
            team=team, game=self.rl, active_from=now - timezone.timedelta(days=1),
        )
        self.unknown_lineup = models.Lineup.objects.create(
            team=team, game=None, active_from=now - timezone.timedelta(days=2),
        )
        self.url = reverse('admin:csgomatches_match_changelist')

    def match(self, name, lineup_a=None, lineup_b=None):
        return models.Match.objects.create(
            tournament=models.Tournament.objects.create(name=name),
            lineup_a=lineup_a, lineup_b=lineup_b, bestof=1,
        )

    def test_game_filter_uses_match_game_and_replaces_lineup_filters(self):
        cs_match = self.match('CS', self.cs_lineup, self.cs_lineup)
        fallback_match = self.match('Fallback', self.unknown_lineup, self.cs_lineup)
        no_a_match = self.match('No A', lineup_b=self.cs_lineup)
        rl_match = self.match('RL', self.rl_lineup, self.cs_lineup)
        unknown_match = self.match('Unknown', self.unknown_lineup)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        filters = response.context['cl'].filter_specs
        self.assertEqual(len(filters), 1)
        self.assertEqual(filters[0].title, 'Game')
        self.assertEqual(set(filters[0].lookup_choices), {(self.cs.pk, 'Counter-Strike'), (self.rl.pk, 'Rocket League')})
        self.assertEqual(response.context['cl'].queryset.count(), 5)

        cs_response = self.client.get(self.url, {'game': self.cs.pk})
        self.assertEqual(
            set(cs_response.context['cl'].queryset.values_list('pk', flat=True)),
            {cs_match.pk, fallback_match.pk, no_a_match.pk},
        )
        rl_response = self.client.get(self.url, {'game': self.rl.pk})
        self.assertEqual(set(rl_response.context['cl'].queryset.values_list('pk', flat=True)), {rl_match.pk})
        self.assertNotIn(unknown_match.pk, cs_response.context['cl'].queryset.values_list('pk', flat=True))

    def test_invalid_game_filter_is_rejected(self):
        response = self.client.get(self.url, {'game': 'invalid'})
        self.assertEqual(response.status_code, 302)


class AdminVersionFooterTest(TestCase):
    def setUp(self):
        self.client.force_login(
            User.objects.create_superuser('version-admin', 'admin@example.com', 'test-password'),
        )

    def test_footer_displays_framework_python_and_git_versions(self):
        import django
        import platform
        from csgomatches import VERSION
        from csgomatches.templatetags.admin_metadata import get_git_metadata

        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '#container > .main {', html=False)
        self.assertContains(response, 'flex: 0 0 auto;', html=False)
        self.assertContains(response, f'Django {django.get_version()}')
        self.assertContains(response, f"ckw-csgo {'.'.join(map(str, VERSION))}")
        self.assertContains(response, f"Branch {get_git_metadata()['branch']}")
        self.assertContains(response, f"Commit {get_git_metadata()['commit']}")
        self.assertContains(response, get_git_metadata()['commit_date'])
        self.assertContains(response, f'Python {platform.python_version()}')


@override_settings(ROOT_URLCONF='csgomatches.urls')
class HLTVImportQueueTest(TestCase):
    def setUp(self):
        import base64

        self.user = User.objects.create_superuser('importer', 'importer@example.com', 'test-password')
        self.client.force_login(self.user)
        self.auth = {'HTTP_AUTHORIZATION': 'Basic ' + base64.b64encode(b'importer:test-password').decode()}
        self.url = reverse('admin:csgomatches_match_create_from_hltv')
        self.claim_url = reverse('hltv_import-claim')
        self.hltv_url = 'https://www.hltv.org/matches/2400722/big-vs-nexus'

    def enqueue(self):
        response = self.client.post(self.url, {'hltv_url': self.hltv_url})
        self.assertEqual(response.status_code, 302)
        return models.HLTVImportJob.objects.filter(
            hltv_match_id='2400722', status__in=['pending', 'processing'],
        ).get()

    def claim(self):
        return self.client.post(self.claim_url, data={}, content_type='application/json', **self.auth)

    def finish(self, job_id, payload):
        return self.client.post(
            reverse('hltv_import-finish', args=[job_id]), data=payload,
            content_type='application/json', **self.auth,
        )

    def test_schedule_check_shifts_all_map_times_by_same_offset(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        start = timezone.now().replace(microsecond=0) + timezone.timedelta(hours=3)
        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 3, 'maps': [],
        })
        models.MatchMap.objects.filter(match=match, map_nr=2).update(
            starting_at=start + timezone.timedelta(minutes=80),
        )
        original_times = list(match.matchmap_set.order_by('map_nr').values_list('starting_at', flat=True))
        original_slug = match.slug
        job = self.claim().json()['job']
        new_start = start + timezone.timedelta(hours=2)
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
            f'<div class="timeAndEvent"><div class="time" data-unix="{int(new_start.timestamp() * 1000)}"></div>'
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{int(new_start.timestamp() * 1000)}">'
            '2h : 0m : 0s</div></div>'
        )
        self.assertEqual(self.finish(job['id'], {'token': job['token'], 'html': html}).json()['status'], 'completed')
        match.refresh_from_db()
        self.assertEqual(match.first_map_at, new_start)
        self.assertEqual(match.slug, original_slug)
        self.assertEqual(
            list(match.matchmap_set.order_by('map_nr').values_list('starting_at', flat=True)),
            [value + timezone.timedelta(hours=2) for value in original_times],
        )
        self.assertIsNone(self.claim().json()['job'])

        models.HLTVImportJob.objects.filter(pk=job['id']).update(
            updated_at=timezone.now() - timezone.timedelta(minutes=16),
        )
        earlier = self.claim().json()['job']
        earlier_start = start - timezone.timedelta(minutes=45)
        html = html.replace(str(int(new_start.timestamp() * 1000)), str(int(earlier_start.timestamp() * 1000)))
        self.assertEqual(self.finish(earlier['id'], {'token': earlier['token'], 'html': html}).json()['status'], 'completed')
        match.refresh_from_db()
        self.assertEqual(match.first_map_at, earlier_start)
        self.assertEqual(
            list(match.matchmap_set.order_by('map_nr').values_list('starting_at', flat=True)),
            [value - timezone.timedelta(minutes=45) for value in original_times],
        )

    def test_schedule_check_catches_late_postponement_but_skips_started_matches(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        now = timezone.now().replace(microsecond=0)

        def create(match_id, minutes_ago):
            return create_match_from_hltv_data({
                'match_id': match_id, 'url': f'https://www.hltv.org/matches/{match_id}/match',
                'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
                'event_name': f'Test {match_id}', 'started_at': now - timezone.timedelta(minutes=minutes_ago),
                'bestof': 1, 'maps': [],
            })[0]

        too_old = create(2401201, 31)
        played = create(2401202, 20)
        models.MatchMap.objects.filter(match=played).update(rounds_won_team_a=1)
        postponed = create(2401203, 10)
        job = self.claim().json()['job']
        self.assertEqual(job['hltv_match_id'], '2401203')
        new_start = now + timezone.timedelta(hours=2)
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
            f'<div class="timeAndEvent"><div class="time" data-unix="{int(new_start.timestamp() * 1000)}"></div>'
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{int(new_start.timestamp() * 1000)}">'
            '2h : 0m : 0s</div></div>'
        )
        self.assertEqual(self.finish(job['id'], {'token': job['token'], 'html': html}).json()['status'], 'completed')
        postponed.refresh_from_db()
        self.assertEqual(postponed.first_map_at, new_start)
        self.assertEqual(postponed.matchmap_set.get().starting_at, new_start)
        self.assertIsNone(self.claim().json()['job'])
        too_old.refresh_from_db()
        played.refresh_from_db()
        self.assertEqual(too_old.first_map_at, now - timezone.timedelta(minutes=31))
        self.assertEqual(played.first_map_at, now - timezone.timedelta(minutes=20))

    def test_schedule_check_preserves_manual_changes_and_new_scores(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        start = timezone.now().replace(microsecond=0) + timezone.timedelta(hours=3)
        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 1, 'maps': [],
        })
        job = self.claim().json()['job']
        manual_start = start + timezone.timedelta(minutes=20)
        models.MatchMap.objects.filter(match=match).update(starting_at=manual_start)
        models.Match.objects.filter(pk=match.pk).update(first_map_at=manual_start)
        new_start = start + timezone.timedelta(hours=1)
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
            f'<div class="timeAndEvent"><div class="time" data-unix="{int(new_start.timestamp() * 1000)}"></div>'
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{int(new_start.timestamp() * 1000)}">'
            '2h : 0m : 0s</div></div>'
        )
        self.finish(job['id'], {'token': job['token'], 'html': html})
        match.refresh_from_db()
        self.assertEqual(match.first_map_at, manual_start)
        self.assertEqual(match.matchmap_set.get().starting_at, manual_start)

        models.HLTVImportJob.objects.filter(pk=job['id']).update(
            updated_at=timezone.now() - timezone.timedelta(minutes=16),
        )
        job = self.claim().json()['job']
        models.MatchMap.objects.filter(match=match).update(rounds_won_team_b=1)
        self.finish(job['id'], {'token': job['token'], 'html': html})
        match.refresh_from_db()
        self.assertEqual(match.first_map_at, manual_start)
        self.assertEqual(match.matchmap_set.get().starting_at, manual_start)

    def test_schedule_check_rejects_unconfirmed_or_live_countdown(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        start = timezone.now().replace(microsecond=0) + timezone.timedelta(hours=3)
        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 1, 'maps': [],
        })
        new_start = start + timezone.timedelta(hours=1)
        unix = int(new_start.timestamp() * 1000)
        for countdown in (
            '',
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{unix}">LIVE 2:0</div>',
        ):
            with self.subTest(countdown=countdown):
                job = models.HLTVImportJob.objects.create(
                    hltv_match_id='2401204', match=match, is_opponent_check=True,
                )
                claimed = self.claim().json()['job']
                self.assertEqual(claimed['id'], job.pk)
                html = (
                    '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
                    '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
                    f'<div class="timeAndEvent"><div class="time" data-unix="{unix}"></div>{countdown}</div>'
                )
                result = self.finish(job.pk, {'token': claimed['token'], 'html': html}).json()
                self.assertEqual(result['status'], 'failed')
                self.assertIn('bevorstehend', result['error'])
                match.refresh_from_db()
                self.assertEqual(match.first_map_at, start)
                self.assertEqual(match.matchmap_set.get().starting_at, start)

    def test_schedule_check_keeps_missing_or_already_passed_hltv_time(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        now = timezone.now().replace(microsecond=0)
        start = now + timezone.timedelta(hours=3)
        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 1, 'maps': [],
        })
        past = int((now - timezone.timedelta(minutes=1)).timestamp() * 1000)
        for time_markup in (
            '',
            f'<div class="timeAndEvent"><div class="time" data-unix="{past}"></div>'
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{past}">1m</div></div>',
        ):
            with self.subTest(time_markup=time_markup):
                job = models.HLTVImportJob.objects.create(
                    hltv_match_id='2401204', match=match, is_opponent_check=True,
                )
                claimed = self.claim().json()['job']
                self.assertEqual(claimed['id'], job.pk)
                html = (
                    '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
                    '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
                    + time_markup
                )
                result = self.finish(job.pk, {'token': claimed['token'], 'html': html}).json()
                self.assertEqual(result['status'], 'completed')
                match.refresh_from_db()
                self.assertEqual(match.first_map_at, start)
                self.assertEqual(match.matchmap_set.get().starting_at, start)

    def test_schedule_check_rejects_inconsistent_match_map_start(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        start = timezone.now().replace(microsecond=0) + timezone.timedelta(hours=3)
        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', 'B8'], 'team_hltv_ids': [7175, 999],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 1, 'maps': [],
        })
        map_start = start + timezone.timedelta(minutes=20)
        models.MatchMap.objects.filter(match=match).update(starting_at=map_start)
        claimed = self.claim().json()['job']
        unix = int((start + timezone.timedelta(hours=1)).timestamp() * 1000)
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
            f'<div class="timeAndEvent"><div class="time" data-unix="{unix}"></div>'
            f'<div class="countdown" data-time-countdown="LIVE" data-unix="{unix}">1h</div></div>'
        )
        result = self.finish(claimed['id'], {'token': claimed['token'], 'html': html}).json()
        self.assertEqual(result['status'], 'failed')
        self.assertIn('ersten Map', result['error'])
        match.refresh_from_db()
        self.assertEqual(match.first_map_at, start)
        self.assertEqual(match.matchmap_set.get().starting_at, map_start)

    def test_proxy_periodically_fills_unknown_opponent_before_start(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        start = timezone.now() + timezone.timedelta(hours=3)
        data = {
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', None], 'team_hltv_ids': [7175, None],
            'event_name': 'Digital Crusade', 'started_at': start, 'bestof': 3, 'maps': [],
        }
        match, _ = create_match_from_hltv_data(data)
        initial_slug = match.slug
        job = self.claim().json()['job']
        self.assertEqual(job['hltv_match_id'], '2401204')
        html_unknown = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><div class="teamName">Inner Circle/B8 winner</div></div>'
        )
        self.assertEqual(self.finish(job['id'], {'token': job['token'], 'html': html_unknown}).status_code, 200)
        self.assertIsNone(self.claim().json()['job'])
        models.HLTVImportJob.objects.filter(pk=job['id']).update(
            updated_at=timezone.now() - timezone.timedelta(minutes=16),
        )
        second = self.claim().json()['job']
        html_known = html_unknown.replace(
            '<div class="team2-gradient"><div class="teamName">Inner Circle/B8 winner</div></div>',
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>',
        )
        self.assertEqual(self.finish(second['id'], {'token': second['token'], 'html': html_known}).status_code, 200)
        match.refresh_from_db()
        self.assertEqual(match.lineup_b.team.hltv_id, 999)
        self.assertEqual(match.slug, initial_slug)
        self.assertEqual(match.matchmap_set.count(), 3)
        self.assertEqual(models.Match.objects.count(), 1)
        self.assertIsNone(self.claim().json()['job'])

    def test_opponent_check_does_not_override_admin_or_update_after_start(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        data = {
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', None], 'team_hltv_ids': [7175, None],
            'event_name': 'Digital Crusade', 'started_at': timezone.now() + timezone.timedelta(hours=1),
            'bestof': 1, 'maps': [],
        }
        match, _ = create_match_from_hltv_data(data)
        job = self.claim().json()['job']
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
        )
        manual_team = models.Team.objects.create(name='Manual')
        manual = models.Lineup.objects.create(team=manual_team, game=match.lineup_a.game, active_from=timezone.now())
        models.Match.objects.filter(pk=match.pk).update(lineup_b=manual)
        self.finish(job['id'], {'token': job['token'], 'html': html})
        match.refresh_from_db()
        self.assertEqual(match.lineup_b, manual)

        models.Match.objects.filter(pk=match.pk).update(
            lineup_b=None, first_map_at=timezone.now() + timezone.timedelta(minutes=1),
        )
        models.HLTVImportJob.objects.filter(pk=job['id']).update(
            updated_at=timezone.now() - timezone.timedelta(minutes=16),
        )
        second = self.claim().json()['job']
        models.Match.objects.filter(pk=match.pk).update(first_map_at=timezone.now() - timezone.timedelta(seconds=1))
        self.finish(second['id'], {'token': second['token'], 'html': html})
        match.refresh_from_db()
        self.assertIsNone(match.lineup_b)
        self.assertIsNone(self.claim().json()['job'])

    def test_failed_opponent_check_stops_automatic_requests(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', None], 'team_hltv_ids': [7175, None],
            'event_name': 'Digital Crusade', 'started_at': timezone.now() + timezone.timedelta(hours=2),
            'bestof': 1, 'maps': [],
        })
        job = self.claim().json()['job']
        self.finish(job['id'], {'token': job['token'], 'error': 'HLTV HTTP 403'})
        models.HLTVImportJob.objects.filter(pk=job['id']).update(
            updated_at=timezone.now() - timezone.timedelta(hours=1),
        )
        self.assertIsNone(self.claim().json()['job'])
        self.assertIsNone(match.lineup_b)

    def test_expired_opponent_job_is_not_sent_to_proxy(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', None], 'team_hltv_ids': [7175, None],
            'event_name': 'Digital Crusade', 'started_at': timezone.now() + timezone.timedelta(hours=2),
            'bestof': 1, 'maps': [],
        })
        job = models.HLTVImportJob.objects.create(
            hltv_match_id='2401204', match=match, is_opponent_check=True,
        )
        models.Match.objects.filter(pk=match.pk).update(first_map_at=timezone.now() - timezone.timedelta(minutes=31))
        manual = self.enqueue()
        self.assertEqual(self.claim().json()['job']['id'], manual.pk)
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.COMPLETED)

    def test_opponent_check_rejects_changed_hltv_id(self):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data

        match, _ = create_match_from_hltv_data({
            'match_id': 2401204, 'url': 'https://www.hltv.org/matches/2401204/match',
            'team_names': ['HEROIC', None], 'team_hltv_ids': [7175, None],
            'event_name': 'Digital Crusade', 'started_at': timezone.now() + timezone.timedelta(hours=2),
            'bestof': 1, 'maps': [],
        })
        job = self.claim().json()['job']
        models.Match.objects.filter(pk=match.pk).update(hltv_match_id='2401205')
        html = (
            '<div class="team1-gradient"><a href="/team/7175/heroic"><div class="teamName">HEROIC</div></a></div>'
            '<div class="team2-gradient"><a href="/team/999/b8"><div class="teamName">B8</div></a></div>'
        )
        self.assertEqual(self.finish(job['id'], {'token': job['token'], 'html': html}).json()['status'], 'failed')
        match.refresh_from_db()
        self.assertIsNone(match.lineup_b)
        self.assertFalse(models.Team.objects.filter(hltv_id=999).exists())

    def test_hltv_link_defaults_to_https_without_changing_explicit_schemes(self):
        import warnings
        from unittest.mock import patch
        from csgomatches.utils.scrapers.hltv import extract_hltv_match_id

        for prefix, expected_prefix in (('', 'https://'), ('https://', 'https://'), ('http://', 'http://')):
            with self.subTest(prefix=prefix), warnings.catch_warnings(record=True) as caught, \
                    patch('csgomatches.utils.scrapers.hltv.extract_hltv_match_id',
                          wraps=extract_hltv_match_id) as extract_match_id:
                warnings.simplefilter('always', DeprecationWarning)
                response = self.client.post(
                    self.url, {'hltv_url': prefix + 'www.hltv.org/matches/2400722/big-vs-nexus'},
                )

                self.assertEqual(response.status_code, 302)
                extract_match_id.assert_called_once_with(
                    expected_prefix + 'www.hltv.org/matches/2400722/big-vs-nexus',
                )
                self.assertFalse(any('default scheme will be changed' in str(w.message) for w in caught))
        self.assertTrue(models.HLTVImportJob.objects.filter(hltv_match_id='2400722').exists())

    def test_queue_deduplicates_and_is_visible_while_proxy_is_offline(self):
        job = self.enqueue()
        self.enqueue()
        self.assertEqual(models.HLTVImportJob.objects.count(), 1)
        self.assertEqual(job.status, models.HLTVImportJob.Status.PENDING)
        response = self.client.get(reverse('admin:csgomatches_match_hltv_import_status', args=[job.pk]))
        self.assertContains(response, 'Wartet auf Proxy')
        self.assertContains(response, 'bleibt gespeichert')
        self.assertEqual(Client().post(self.claim_url).status_code, 401)

    def test_queue_admin_lists_all_jobs_and_filters_status(self):
        queue_url = reverse('admin:csgomatches_hltvimportjob_changelist')
        pending = self.enqueue()
        failed = models.HLTVImportJob.objects.create(
            hltv_match_id='1000002', status=models.HLTVImportJob.Status.FAILED, error='HLTV HTTP 403',
        )
        models.HLTVImportJob.objects.create(
            hltv_match_id='1000003', status=models.HLTVImportJob.Status.PROCESSING,
        )
        models.HLTVImportJob.objects.create(
            hltv_match_id='1000004', status=models.HLTVImportJob.Status.COMPLETED,
        )
        for i in range(21):
            models.HLTVImportJob.objects.create(hltv_match_id=str(1100000 + i))

        response = self.client.get(queue_url)
        self.assertContains(response, 'HLTV-Importwarteschlange')
        self.assertContains(response, '2400722')
        self.assertContains(response, '1100020')
        self.assertContains(response, 'Wartet auf Proxy')
        self.assertContains(response, 'In Bearbeitung')
        self.assertContains(response, 'Abgeschlossen')
        self.assertContains(response, 'HLTV HTTP 403')
        self.assertContains(response, reverse('admin:csgomatches_match_hltv_import_status', args=[failed.pk]))
        self.assertContains(self.client.get(reverse('admin:csgomatches_match_changelist')), queue_url)
        jobs = list(response.context['cl'].result_list)
        self.assertEqual(jobs[0], pending)
        self.assertEqual(jobs[1].status, models.HLTVImportJob.Status.PROCESSING)
        self.assertEqual(jobs[-1].status, models.HLTVImportJob.Status.COMPLETED)
        filtered = self.client.get(queue_url, {'status__exact': 'pending'})
        self.assertContains(filtered, pending.hltv_match_id)
        self.assertNotContains(filtered, failed.hltv_match_id)

    def test_queue_admin_respects_permissions_and_never_exposes_claim_token(self):
        import uuid
        from django.contrib.auth.models import Permission

        token = uuid.uuid4()
        job = models.HLTVImportJob.objects.create(
            hltv_match_id='2400722', status=models.HLTVImportJob.Status.PROCESSING, claim_token=token,
        )
        queue_url = reverse('admin:csgomatches_hltvimportjob_changelist')
        detail_url = reverse('admin:csgomatches_hltvimportjob_change', args=[job.pk])
        staff = User.objects.create_user('staff', is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(queue_url).status_code, 403)
        staff.user_permissions.add(Permission.objects.get(codename='add_match', content_type__app_label='csgomatches'))
        self.client.force_login(staff)
        self.assertContains(self.client.get(queue_url), '2400722')
        self.assertNotContains(self.client.get(detail_url), str(token))
        self.assertEqual(self.client.post(detail_url, {'status': 'completed'}).status_code, 403)
        self.assertEqual(self.client.post(reverse('admin:csgomatches_hltvimportjob_delete', args=[job.pk])).status_code, 403)
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.PROCESSING)

    def test_claim_result_creates_match_and_rejects_replayed_results(self):
        job = self.enqueue()
        claimed = self.claim().json()['job']
        self.assertEqual(claimed['id'], job.pk)
        self.assertIsNone(self.claim().json()['job'])
        html = (
            '<div class="team1-gradient"><a href="/team/7532/big"><div class="teamName">BIG</div></a></div>'
            '<div class="team2-gradient"><a href="/team/7187/nexus"><div class="teamName">Nexus</div></a></div>'
            '<div class="timeAndEvent"><div class="time" data-unix="1796385600000"></div>'
            '<div class="event"><a>ROG JOURNEY Winter 2026</a></div></div>'
            '<div class="best-of">Best of 3</div>'
        )
        response = self.finish(job.pk, {'token': claimed['token'], 'html': html})
        self.assertEqual(response.status_code, 200)
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.COMPLETED)
        self.assertEqual(job.match.lineup_a.team.hltv_id, 7532)
        self.assertEqual(job.match.lineup_b.team.hltv_id, 7187)
        self.assertEqual(job.match.matchmap_set.count(), 3)
        self.assertEqual(self.finish(job.pk, {'token': claimed['token'], 'html': html}).status_code, 409)
        self.assertEqual(models.Match.objects.count(), 1)

    def test_invalid_page_fails_without_creating_a_match(self):
        job = self.enqueue()
        claimed = self.claim().json()['job']
        response = self.finish(job.pk, {'token': claimed['token'], 'html': '<title>Access denied</title>'})
        self.assertEqual(response.status_code, 200)
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.FAILED)
        self.assertIn('Teams', job.error)
        self.assertFalse(models.Match.objects.exists())

    def test_stale_claim_is_recovered_and_old_token_is_rejected(self):
        job = self.enqueue()
        first = self.claim().json()['job']
        models.HLTVImportJob.objects.filter(pk=job.pk).update(
            claimed_at=timezone.now() - timezone.timedelta(minutes=6),
        )
        second = self.claim().json()['job']
        self.assertNotEqual(first['token'], second['token'])
        self.assertEqual(self.finish(job.pk, {'token': first['token'], 'error': 'old'}).status_code, 409)
        self.assertEqual(self.finish(job.pk, {'token': second['token'], 'error': 'HLTV HTTP 403'}).status_code, 200)
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.FAILED)
        self.assertEqual(job.error, 'HLTV HTTP 403')
        self.assertContains(self.client.get(reverse('admin:csgomatches_match_hltv_import_status', args=[job.pk])), 'HLTV HTTP 403')
        self.enqueue()
        self.assertEqual(models.HLTVImportJob.objects.count(), 2)

    def test_proxy_fetches_and_submits_job(self):
        import importlib.util
        import os
        from unittest.mock import Mock, patch
        from urllib.parse import urlparse

        job = self.enqueue()
        spec = importlib.util.spec_from_file_location(
            'WSB_Proxy', os.path.join(os.path.dirname(__file__), 'apps', 'WSB_Proxy.py'))
        proxy_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(proxy_module)
        proxy = proxy_module.WSBProxy('importer', 'test-password', sync_streams=False)

        def post(url, **kwargs):
            response = self.client.post(
                urlparse(url).path, data=kwargs.get('json', {}),
                content_type='application/json', **self.auth,
            )
            result = Mock()
            result.raise_for_status.side_effect = lambda: self.assertEqual(response.status_code, 200)
            result.json.return_value = response.json()
            return result

        html = (
            '<div class="team1-gradient"><a href="/team/7532/big"><div class="teamName">BIG</div></a></div>'
            '<div class="team2-gradient"><a href="/team/7187/nexus"><div class="teamName">Nexus</div></a></div>'
            '<div class="timeAndEvent"><div class="time" data-unix="1796385600000"></div>'
            '<div class="event"><a>ROG JOURNEY Winter 2026</a></div></div>'
            '<div class="best-of">Best of 3</div>'
        )
        with patch.object(proxy_module.requests, 'post', side_effect=post), \
                patch.object(proxy_module.cffi_requests, 'get', return_value=Mock(status_code=200, text=html)):
            proxy.process_hltv_import()
        job.refresh_from_db()
        self.assertEqual(job.status, job.Status.COMPLETED)
        self.assertEqual(job.match.hltv_match_id, '2400722')

        failed_job = self.enqueue()
        with patch.object(proxy_module.requests, 'post', side_effect=post), \
                patch.object(proxy_module.cffi_requests, 'get', return_value=Mock(status_code=403)):
            proxy.process_hltv_import()
        failed_job.refresh_from_db()
        self.assertEqual(failed_job.status, failed_job.Status.FAILED)
        self.assertIn('HTTP 403', failed_job.error)
        self.assertEqual(models.Match.objects.count(), 1)


class HLTVStreamParserTest(TestCase):
    def test_stream_preferences_filter_new_imports_without_removing_existing_links(self):
        import importlib.util
        import os
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location(
            'WSB_Proxy', os.path.join(os.path.dirname(__file__), 'apps', 'WSB_Proxy.py'))
        wsb_proxy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wsb_proxy)

        def stream(host, channel, title, country='de'):
            return {'url': f'https://{host}/{channel}', 'title': title, 'country': country}

        other = stream('kick.com', 'journey', 'JOURNEY', 'world')
        french = stream('twitch.tv', 'croissantstrike', 'Croissant Strike', 'fr')
        red = stream('twitch.tv', 'redcs', 'red')
        twitch = stream('twitch.tv', 'zonixxcs', ' Zonixx ')
        kick = stream('kick.com', 'zonixx', 'zonixx')
        kick_only = stream('kick.com', 'another', 'Another caster')
        streams = [other, french, red, kick, twitch, kick_only]
        self.assertEqual(wsb_proxy.select_hltv_streams(streams), [red, twitch, kick_only])
        self.assertEqual(wsb_proxy.select_hltv_streams([other, french]), [other])
        self.assertEqual(wsb_proxy.select_hltv_streams([]), [])
        self.assertEqual(wsb_proxy.select_hltv_streams([
            stream('kick.com', 'same', ''), stream('twitch.tv', 'same', ''),
        ]), [stream('twitch.tv', 'same', '')])

        proxy = wsb_proxy.WSBProxy(sync_streams=False)
        match = {'id': 42, 'hltv_match_id': 123, 'streams': [other, red]}
        with patch.object(proxy, 'fetch_hltv_streams', return_value=streams), \
                patch.object(proxy, 'update_wannspieltbig_streams') as update:
            proxy.sync_hltv_streams([match])
        update.assert_called_once_with(42, [twitch, kick_only])
        self.assertEqual(match['streams'], [other, red])

    def test_stream_country_fallback_order_excludes_ru(self):
        import importlib.util
        import os
        spec = importlib.util.spec_from_file_location(
            'WSB_Proxy', os.path.join(os.path.dirname(__file__), 'apps', 'WSB_Proxy.py'))
        proxy_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(proxy_module)

        def stream(country):
            return {'url': f'https://twitch.tv/{country}', 'title': country, 'country': country}

        de, en, eu, world, fr, ru = [stream(country) for country in ('DE', 'gb', 'eu', 'world', 'fr', 'ru')]
        select = proxy_module.select_hltv_streams
        self.assertEqual(select([ru, fr, world, en, de]), [de])
        self.assertEqual(select([ru, fr, world, en]), [en])
        self.assertEqual(select([ru, world, fr, eu]), [world])
        self.assertEqual(select([ru, fr, eu]), [fr, eu])
        self.assertEqual(select([ru]), [])

    def test_parse_hltv_streams_reads_country_url_title_and_viewers(self):
        import importlib.util
        import os
        spec = importlib.util.spec_from_file_location(
            'WSB_Proxy', os.path.join(os.path.dirname(__file__), 'apps', 'WSB_Proxy.py'))
        wsb_proxy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wsb_proxy)
        parse_hltv_streams, stream_key = wsb_proxy.parse_hltv_streams, wsb_proxy.stream_key

        html = (
            '<a class="stream-box hltv-live" href="/live?matchId=1">HLTV Live</a>'
            '<div class="stream-box" data-stream-country="de" data-stream-provider="twitch">'
            '<div class="stream-box-embed" data-stream-embed="https://player.twitch.tv/?channel=redcs">'
            '<img class="stream-flag flag" title="Germany"/>red</div>'
            '<div class="watchbox-right"><span class="viewers gtSmartphone-only">995</span>'
            '<span class="viewers smartphone-only">995</span>'
            '<div class="external-stream"><a href="https://www.twitch.tv/redcs"></a></div></div></div>'
            '<div class="stream-box " data-stream-provider="kick" data-stream-country="world">'
            '<div class="stream-box-embed" data-stream-embed="https://player.kick.com/draculancs?autoplay=true">'
            '<img alt="Other" src="/img/static/flags/30x20/WORLD.gif" class="stream-flag flag" title="Other">'
            'DraculaN</div><div class="watchbox-right"><span class="viewers left-right-padding gtSmartphone-only">'
            '3504</span><div class="external-stream"><a href="https://kick.com/draculancs"></a></div></div></div>'
        )

        self.assertEqual(parse_hltv_streams(html), [{
            'url': 'https://www.twitch.tv/redcs', 'country': 'de', 'provider': 'twitch',
            'title': 'red', 'viewers': 995,
        }, {
            'url': 'https://kick.com/draculancs', 'country': 'world', 'provider': 'kick',
            'title': 'DraculaN', 'viewers': 3504,
        }])
        self.assertEqual(stream_key('https://twitch.tv/RedCS/'), stream_key('https://www.twitch.tv/redcs'))

    def test_select_stream_matches_uses_seven_day_window_not_only_today(self):
        import importlib.util
        import os
        from datetime import datetime, timedelta, timezone as dt_timezone
        spec = importlib.util.spec_from_file_location(
            'WSB_Proxy', os.path.join(os.path.dirname(__file__), 'apps', 'WSB_Proxy.py'))
        wsb_proxy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wsb_proxy)
        proxy = wsb_proxy.WSBProxy(sync_streams=False)
        now = datetime.now(dt_timezone.utc)
        big = wsb_proxy.HLTV_BIG_TEAMS_IDS[0]

        def match(match_id, days, **extra):
            return {'id': match_id, 'hltv_match_id': 100 + match_id,
                    'first_map_at': (now + timedelta(days=days)).isoformat(),
                    'lineup_a': {'team': {'hltv_id': big}}, 'lineup_b': {'team': {'hltv_id': 1}}, **extra}

        selected = proxy.select_stream_matches([
            match(1, 0.1), match(2, 5), match(3, 9), match(4, 1, has_ended=True),
            match(5, 1, hltv_match_id=None), {**match(6, 1), 'lineup_a': {'team': {'hltv_id': 1}}},
        ])

        self.assertEqual([m['id'] for m in selected], [1, 2])
        proxy.streams_fetched_at[2] = proxy.streams_fetched_at[1] = __import__('time').time() - 1000
        self.assertFalse(proxy.streams_refresh_due(match(2, 5)))
        self.assertTrue(proxy.streams_refresh_due(match(1, 0.1)))  # within 24h: 15 min interval
