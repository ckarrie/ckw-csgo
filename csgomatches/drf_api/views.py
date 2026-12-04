import uuid

from django.utils import timezone
from django.utils.decorators import method_decorator
from django.template.loader import render_to_string
from django.views.decorators.cache import cache_page
from django.db import transaction
from django.db.models import Q
from rest_framework import viewsets, mixins, pagination, views, routers, renderers, permissions, authentication, serializers, status
from rest_framework.decorators import action
from django.apps import apps
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from . import ser
from . import ser_objects
from . import renderer as cs_renderer
from . import filters as cs_filters

from csgomatches.utils.scrapers.faceit import check_hubs_for_matches


class CSGOPagination(pagination.LimitOffsetPagination):
    max_limit = 50
    default_limit = 20


class CSGOView(views.APIView):
    pagination_class = CSGOPagination

    def get_renderers(self):
        rend = super(CSGOView, self).get_renderers()
        for r in rend:
            if isinstance(r, renderers.BrowsableAPIRenderer):
                r.template = 'csgomatches/rest_framework/csgo_api.html'

        return rend

    @property
    def name(self):
        return "API für " + self.request.build_absolute_uri()


class CSGOAPIRootView(CSGOView, routers.APIRootView):
    def get_view_description(self, html=False):
        if html:
            return render_to_string('csgomatches/rest_framework/api_description.html')
        return "Willkommen"

    def get_view_name(self):
        return "Browse API"

    def get_renderers(self):
        rend = super(CSGOAPIRootView, self).get_renderers()
        for r in rend:
            if isinstance(r, renderers.BrowsableAPIRenderer):
                r.template = 'csgomatches/rest_framework/csgo_api.html'

        return rend


class TeamViewSet(CSGOView, viewsets.ReadOnlyModelViewSet):
    """
    CSGO Teams
    """
    queryset = apps.get_model('csgomatches.Team').objects.all()
    serializer_class = ser.CSGOTeamSerializer

    def get_view_name(self):
        return 'Teams'


class TournamentViewSet(CSGOView, viewsets.ReadOnlyModelViewSet):
    queryset = apps.get_model('csgomatches.Tournament').objects.all()
    serializer_class = ser.CSGOTournamentSerializer

    def get_view_name(self):
        return 'Tournaments'


class MatchViewSet(CSGOView, viewsets.ReadOnlyModelViewSet):
    queryset = apps.get_model('csgomatches.Match').objects.prefetch_related('externallink_set')
    serializer_class = ser.CSGOMatchSerializer

    def get_view_name(self):
        return 'Matches (all)'

    @method_decorator(cache_page(60 * 5))
    def list(self, request, *args, **kwargs):
        return super(MatchViewSet, self).list(request, *args, **kwargs)


class MatchUpcomingViewSet(CSGOView, viewsets.ReadOnlyModelViewSet):
    queryset = apps.get_model('csgomatches.Match').objects.filter(
        first_map_at__gte=timezone.now() - timezone.timedelta(days=1)
    ).prefetch_related('externallink_set')
    serializer_class = ser.CSGOMatchSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = cs_filters.MatchTeamFilter

    def get_view_name(self):
        return 'Matches (today and upcoming), filterable by team name and game'

    @method_decorator(cache_page(10))
    def list(self, request, *args, **kwargs):
        return super(MatchUpcomingViewSet, self).list(request, *args, **kwargs)


class LineupViewSet(CSGOView, viewsets.ReadOnlyModelViewSet):
    queryset = apps.get_model('csgomatches.Lineup').objects.all()
    serializer_class = ser.CSGOLineupSerializer

    def get_view_name(self):
        return 'Team Lineups'

    @method_decorator(cache_page(60 * 5))
    def list(self, request, *args, **kwargs):
        return super(LineupViewSet, self).list(request, *args, **kwargs)


class HLTVLiveScoreViewSet(CSGOView, mixins.RetrieveModelMixin, mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    Get HLTV Live Score from any Match
    """

    def get_view_name(self):
        return 'Matches (mit HLTV.org Scoreboard)'

    def get_queryset(self):
        last_7_days = timezone.now() - timezone.timedelta(days=7)
        return apps.get_model('csgomatches.Match').objects.filter(
            hltv_match_id__isnull=False,
            first_map_at__gte=last_7_days
        )

    def get_serializer(self, *args, **kwargs):
        ser_by_action = {
            'list': ser.CSGOMatchSerializer,
            'retrieve': ser.HLTVMatchSerializer,
            'create': ser.HLTVMatchSerializer,
        }
        ser_class = ser_by_action[self.action]
        kwargs['context'] = self.get_serializer_context()
        return ser_class(*args, **kwargs)

    def get_renderer_context(self):
        ctx = super(HLTVLiveScoreViewSet, self).get_renderer_context()
        indent = 2
        if not ctx.get('indent'):
            ctx.update({'indent': indent})
        return ctx

    def get_object(self):
        hltv_match_id = int(self.kwargs.get('pk'))
        hltv_match_instance = ser_objects.HLTVMatch(hltv_match_id=hltv_match_id)
        return hltv_match_instance

class MatchMapUpdateView(CSGOView, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = (permissions.IsAdminUser, )
    authentication_classes = (authentication.BasicAuthentication, )
    queryset = apps.get_model('csgomatches.MatchMap').objects.all()
    serializer_class = ser.CSGOMatchMapUpdateSerializer


class MatchStreamsUpdateView(CSGOView, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """
    Add cast links (e.g. German casts listed on HLTV) to a match. Used by WSB_Proxy.
    """
    permission_classes = (permissions.IsAdminUser, )
    authentication_classes = (authentication.BasicAuthentication, )
    queryset = apps.get_model('csgomatches.Match').objects.all()
    serializer_class = ser.CSGOMatchStreamsUpdateSerializer


class HLTVImportResultSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    html = serializers.CharField(required=False, allow_blank=False, max_length=1500000)
    error = serializers.CharField(required=False, allow_blank=False, max_length=1000)

    def validate(self, attrs):
        if ('html' in attrs) == ('error' in attrs):
            raise serializers.ValidationError('Either html or error is required.')
        return attrs


class HLTVImportJobView(CSGOView, viewsets.ViewSet):
    authentication_classes = (authentication.BasicAuthentication,)
    permission_classes = (permissions.IsAdminUser,)

    @action(detail=False, methods=['post'])
    def claim(self, request):
        job_model = apps.get_model('csgomatches.HLTVImportJob')
        now = timezone.now()
        with transaction.atomic():
            job = job_model.objects.select_for_update().filter(
                Q(status=job_model.Status.PENDING) |
                Q(status=job_model.Status.PROCESSING, claimed_at__lt=now - timezone.timedelta(minutes=5))
            ).order_by('created_at', 'pk').first()
            if not job:
                return Response({'job': None})
            job.status = job_model.Status.PROCESSING
            job.claimed_at = now
            job.claim_token = uuid.uuid4()
            job.save(update_fields=['status', 'claimed_at', 'claim_token', 'updated_at'])
            return Response({'job': {
                'id': job.pk, 'hltv_match_id': job.hltv_match_id, 'token': str(job.claim_token),
            }})

    @action(detail=True, methods=['post'])
    def finish(self, request, pk=None):
        from csgomatches.utils.scrapers.hltv import create_match_from_hltv_data, parse_hltv_match

        serializer = HLTVImportResultSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job_model = apps.get_model('csgomatches.HLTVImportJob')
        with transaction.atomic():
            job = job_model.objects.select_for_update().filter(pk=pk).first()
            if not job:
                return Response({'detail': 'Importauftrag nicht gefunden.'}, status=status.HTTP_404_NOT_FOUND)
            if job.status != job_model.Status.PROCESSING or job.claim_token != serializer.validated_data['token']:
                return Response({'detail': 'Importauftrag nicht mehr reserviert.'}, status=status.HTTP_409_CONFLICT)
            error = serializer.validated_data.get('error')
            if not error:
                try:
                    data = parse_hltv_match(serializer.validated_data['html'], int(job.hltv_match_id))
                    job.match, _ = create_match_from_hltv_data(data)
                except ValueError as exc:
                    error = str(exc)
            job.error = error or ''
            job.status = job_model.Status.FAILED if error else job_model.Status.COMPLETED
            job.claim_token = None
            job.save(update_fields=['status', 'match', 'error', 'claim_token', 'updated_at'])
            return Response({'status': job.status, 'error': job.error})


class FaceitProLeagueMatchesView(CSGOView, viewsets.ViewSet):
    serializer_class = ser.FaceitProLeagueMatchesSerializer

    def get_instances(self):
        m_instances = []
        faceit_dict = check_hubs_for_matches()
        looked_up_nicknames = faceit_dict.get('looked_up_nicknames', [])
        matches_dict = faceit_dict.get('matches', [])
        for match_nr, match_data in matches_dict.items():
            if match_data.get('players', []):
                faceit_match = ser_objects.FPLMatch(nr=match_nr, match_data=match_data, looked_up_nicknames=looked_up_nicknames)
                m_instances.append(faceit_match)
        return m_instances

    def list(self, request):
        serializer = ser.FaceitProLeagueMatchesSerializer(
            instance=self.get_instances(),
            many=True
        )
        return Response(serializer.data)
