from urllib.parse import parse_qs, urlparse

STREAM_LINK_TYPE = 'twitch_cast'

# HLTV stream country codes (data-stream-country) -> flag names in static/csgomatches/flags
COUNTRY_FLAGS = {
    'de': 'de',
    'at': 'austria',
    'ch': 'switzerland',
    'world': 'nasa-of-the-earth',
    'gb': 'en',
    'uk': 'en',
    'us': 'en',
    'au': 'australia',
    'ca': 'canada',
    'eu': 'eu',
    'fr': 'france',
    'es': 'spain',
    'pt': 'portugal',
    'br': 'brazil',
    'it': 'italy',
    'nl': 'the-netherlands',
    'be': 'belgium',
    'pl': 'poland',
    'cz': 'czech-republic',
    'sk': 'slovakia',
    'hu': 'hungary',
    'ro': 'romania',
    'bg': 'bulgaria',
    'rs': 'serbia',
    'hr': 'croatia',
    'ru': 'russia',
    'ua': 'ukraine',
    'by': 'belarus',
    'tr': 'turkey',
    'se': 'sweden',
    'dk': 'denmark',
    'no': 'norway',
    'fi': 'finland',
    'ee': 'estonia',
    'lv': 'latvia',
    'il': 'israel',
    'cn': 'china',
    'jp': 'japan',
    'kr': 'south-korea',
    'ar': 'argentina',
    'cl': 'chile',
    'mx': 'mexico',
}
DEFAULT_FLAG = 'eu'

_PLATFORM_HOSTS = {
    'twitch.tv': 'twitch',
    'player.twitch.tv': 'twitch',
    'kick.com': 'kick',
    'player.kick.com': 'kick',
    'youtube.com': 'youtube',
    'youtu.be': 'youtube',
}


def country_to_flag(country) -> str:
    return COUNTRY_FLAGS.get((country or '').strip().lower(), DEFAULT_FLAG)


def parse_stream_url(url: str) -> tuple[str, str]:
    """Return (platform, channel_name) for a stream URL, e.g. ('twitch', 'redcs')."""
    parsed = urlparse(url or '')
    host = parsed.netloc.lower().split(':')[0]
    for prefix in ('www.', 'm.'):
        host = host.removeprefix(prefix)
    platform = _PLATFORM_HOSTS.get(host, host)
    segments = [segment for segment in parsed.path.split('/') if segment]
    if platform == 'twitch' and host.startswith('player.'):
        channel_name = parse_qs(parsed.query).get('channel', [''])[0]
    elif platform == 'youtube':
        channel_name = '/'.join(segments)
    else:
        channel_name = segments[0] if segments else ''
    if platform in ('twitch', 'kick'):
        channel_name = channel_name.lower()
    return platform, channel_name


def normalize_stream_url(url: str) -> str:
    platform, channel_name = parse_stream_url(url)
    if channel_name and platform == 'twitch':
        return f'https://www.twitch.tv/{channel_name}'
    if channel_name and platform == 'kick':
        return f'https://kick.com/{channel_name}'
    return url
