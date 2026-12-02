# Wannspieltbig Apps

## WSB_Proxy

### Version naming scheme

`WSB_Proxy.<YEAR>.<MONTH>.<RELEASE NR>.bin`

### Generating binary

```bash
cd ~/workspace/venvs/wannspieltbig_v3/
source bin/activate
cd ~/workspace/src/github/ckw-csgo/
pyinstaller --onefile --windowed --collect-data random_user_agent csgomatches/apps/WSB_Proxy.py
```

Generated Files are in `~/workspace/src/github/ckw-csgo/dist`

### Usage

```
usage: WSB_Proxy.2026.1.1.bin [-h] [--interval INTERVAL] --auth_user AUTH_USER --auth_pass AUTH_PASS [--no_streams]
```

- `--interval 60`: Sleeping for `interval` seconds before next fetch, defaults to 60 seconds
- `--auth_user <username>`: Your Staff Wannspieltbig.de Username
- `--auth_pass <password>`: Your Staff Wannspieltbig.de Password
- `--no_streams`: Do not sync casts from HLTV match pages to WSB

### Stream (cast) sync

For today's BIG matches with an HLTV match ID the proxy reads the stream list of the HLTV match page
(every 2 minutes once the match has started, otherwise every 15 minutes) and adds casts that are
missing on WSB via `PUT /api/match_streams/<match_id>/` (staff Basic Auth). Existing links are never
changed or removed. HLTV is protected by Cloudflare, so this requires `curl_cffi`; without it the
stream sync is disabled with a warning.
