# Wannspieltbig Apps

## WSB_Proxy

### Version naming scheme

`WSB_Proxy.<YEAR>.<MONTH>.<RELEASE NR>.bin`

Latest release: [WSB_Proxy 2026.12.1](https://github.com/ckarrie/ckw-csgo/releases/tag/2026.12.1).
Its binary is built for Linux x86_64; binaries are platform-specific.

### Generating binary

```bash
cd ~/workspace/venvs/wannspieltbig_v3/
source bin/activate
cd ~/workspace/src/github/ckw-csgo/
pyinstaller --onefile --windowed --collect-data random_user_agent --name WSB_Proxy.2026.12.1.bin csgomatches/apps/WSB_Proxy.py
```

Generated files are in `~/workspace/src/github/ckw-csgo/dist`. Build on the target
platform; the command above creates the Linux x86_64 binary for the current release.

### Usage

```
usage: WSB_Proxy.2026.12.1.bin [-h] [--interval INTERVAL] --auth_user AUTH_USER --auth_pass AUTH_PASS
                               [--test_hltv_match_id TEST_HLTV_MATCH_ID] [--faceit_api_key FACEIT_API_KEY]
                               [--no_streams] [--debug]
```

- `--interval 60`: Sleeping for `interval` seconds before next fetch, defaults to 60 seconds
- `--auth_user <username>`: Your Staff Wannspieltbig.de Username
- `--auth_pass <password>`: Your Staff Wannspieltbig.de Password
- `--test_hltv_match_id <id>`: HLTV match ID for testing
- `--faceit_api_key <key>`: API key for the FACEIT API
- `--no_streams`: Do not sync casts from HLTV match pages to WSB
- `--debug`: Enable debug logging

### Stream (cast) sync

For all unended BIG matches with an HLTV match ID starting within the next 7 days (not only today, unlike
the live-score sync) the proxy reads the stream list of the HLTV match page (every 2 minutes once the
match has started, every 15 minutes within 24 hours before the start, otherwise hourly) and adds casts that are
missing on WSB via `PUT /api/match_streams/<match_id>/` (staff Basic Auth). Existing links are never
changed or removed. HLTV is protected by Cloudflare, so this requires `curl_cffi`; without it the
stream sync is disabled with a warning.

New imports use only German casts if HLTV lists any; otherwise all languages remain eligible.
If the same caster (matched by the HLTV display name, case-insensitively) is listed on both Twitch
and Kick, only the Twitch cast is imported. Without a display name, the channel name is used.
These rules do not remove previously stored links.

### HLTV match imports

![HLTV match import with local WSB proxy](hltv-match-import.png)

The admin queues match imports; WSB_Proxy claims at most one job per loop, fetches
the HLTV page with `curl_cffi`, and submits it to the staff-authenticated WSB API.
An offline proxy leaves jobs pending; interrupted claims can be picked up again
after five minutes. A 403 or other fetch failure is displayed in the admin and
is not automatically retried. `--no_streams` does not disable match imports.
The match admin links to a read-only import queue with status filters, search,
timestamps, and links to individual results.
Deploy the server changes and migrations, then rebuild and restart WSB_Proxy.
