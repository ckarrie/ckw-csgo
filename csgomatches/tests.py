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
            ('https://kick.com/rog_journey', 'en', 'JOURNEY'),
        })

    def test_update_requires_admin_basic_auth(self):
        response = self._put({'streams': [{'url': 'https://www.twitch.tv/zonixxcs'}]})

        self.assertIn(response.status_code, (401, 403))
        self.assertEqual(self.match.externallink_set.filter(link_type='twitch_cast').count(), 1)


class HLTVStreamParserTest(TestCase):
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
        )

        self.assertEqual(parse_hltv_streams(html), [{
            'url': 'https://www.twitch.tv/redcs', 'country': 'de', 'provider': 'twitch',
            'title': 'red', 'viewers': 995,
        }])
        self.assertEqual(stream_key('https://twitch.tv/RedCS/'), stream_key('https://www.twitch.tv/redcs'))
