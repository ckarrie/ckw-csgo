import logging
import platform
import subprocess
from functools import lru_cache
from pathlib import Path

import django
from django import template

from csgomatches import VERSION


logger = logging.getLogger(__name__)
register = template.Library()


@lru_cache(maxsize=1)
def get_git_metadata():
    repository = Path(__file__).resolve().parents[2]
    try:
        branch = subprocess.run(
            ['git', 'branch', '--show-current'],
            cwd=repository,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
        commit = subprocess.run(
            ['git', 'rev-parse', '--short=12', 'HEAD'],
            cwd=repository,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
        commit_date = subprocess.run(
            ['git', 'show', '-s', '--format=%cs', 'HEAD'],
            cwd=repository,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        logger.warning('Could not read ckw-csgo Git metadata for admin footer: %s', exc)
        branch = commit = commit_date = 'nicht verfügbar'

    return {
        'branch': branch or 'HEAD',
        'commit': commit or 'nicht verfügbar',
        'commit_date': commit_date or 'nicht verfügbar',
    }


@register.simple_tag
def admin_version_info():
    return {
        'django': django.get_version(),
        'app': '.'.join(map(str, VERSION)),
        'python': platform.python_version(),
        **get_git_metadata(),
    }
