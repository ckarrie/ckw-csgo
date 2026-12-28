# Wannspieltbig-Anwendungen

## WSB_Proxy

### Versionsschema

`WSB_Proxy.<JAHR>.<MONAT>.<RELEASE-NR>.bin`

Aktuelles Release: [WSB_Proxy 2026.12.2](https://github.com/ckarrie/ckw-csgo/releases/tag/2026.12.2).
Das Binary benötigt Linux x86_64 und glibc 2.44 oder neuer; Binärdateien sind
plattformabhängig.

### Binary erstellen

```bash
cd ~/workspace/venvs/wannspieltbig_v3/
source bin/activate
cd ~/workspace/src/github/ckw-csgo/
pyinstaller --onefile --windowed --collect-data random_user_agent --name WSB_Proxy.2026.12.2.bin csgomatches/apps/WSB_Proxy.py
```

Die erzeugten Dateien liegen in `~/workspace/src/github/ckw-csgo/dist`. Baue auf
der Zielplattform; der obige Befehl erstellt das Linux-x86_64-Binary des aktuellen Releases.

### Lokal aus dem Quellcode starten

`DEIN_BENUTZERNAME` muss mit dem WSB-Konto übereinstimmen.

```fish
read --silent --prompt-str 'WSB-Passwort: ' wsb_pass
~/workspace/venvs/wannspieltbig_v3/bin/python \
  ~/workspace/src/github/ckw-csgo/csgomatches/apps/WSB_Proxy.py \
  --auth_user DEIN_BENUTZERNAME --auth_pass "$wsb_pass" --interval 20
set --erase wsb_pass
```

Die Eingabe landet nicht in der Shell-History. Der Proxy erhält das Passwort
aber weiterhin als Kommandozeilenargument, das lokal sichtbar sein kann.

### Verwendung

```
Aufruf: WSB_Proxy.2026.12.2.bin [-h] [--interval INTERVAL] --auth_user AUTH_USER --auth_pass AUTH_PASS
                               [--test_hltv_match_id TEST_HLTV_MATCH_ID] [--faceit_api_key FACEIT_API_KEY]
                               [--no_streams] [--debug]
```

- `--interval 60`: Wartezeit zwischen den Abrufen in Sekunden (Standard: 60)
- `--auth_user <username>`: Benutzername eines WSB-Mitarbeiterkontos
- `--auth_pass <password>`: Passwort des WSB-Mitarbeiterkontos
- `--test_hltv_match_id <id>`: HLTV-Match-ID zu Testzwecken
- `--faceit_api_key <key>`: API-Schlüssel für die FACEIT-API
- `--no_streams`: Keine Cast-Links von HLTV-Matchseiten mit WSB synchronisieren
- `--debug`: Debug-Protokollierung aktivieren

### Stream-Synchronisierung (Casts)

Für alle noch nicht beendeten BIG-Matches mit HLTV-Match-ID, die innerhalb der
nächsten sieben Tage starten, ruft der Proxy die Stream-Liste der HLTV-Matchseite
ab (nach Spielbeginn alle zwei Minuten, innerhalb von 24 Stunden vor Beginn alle
15 Minuten, sonst stündlich). Anders als bei der Live-Score-Synchronisierung
werden nicht nur heutige Matches berücksichtigt. Fehlende Casts werden über
`PUT /api/match_streams/<match_id>/` mit HTTP Basic Auth eines Mitarbeiterkontos
ergänzt. Vorhandene Links werden weder geändert noch gelöscht. Da HLTV durch
Cloudflare geschützt ist, benötigt diese Funktion `curl_cffi`; andernfalls wird
die Stream-Synchronisierung mit einer Warnung deaktiviert.

Für neue Casts gilt folgende Priorität: deutsche (`de`), sonst englische
(`en`, `gb`, `uk`, `us`), sonst HLTV „Other“ (`world`), sonst alle übrigen
Länder außer Russland (`ru`). Es wird jeweils nur die erste verfügbare Gruppe
übernommen. HLTV liefert Länderkennzeichen, keine verlässlichen Sprachangaben;
die Zuordnung ist daher eine Näherung. Ist derselbe Caster anhand seines
HLTV-Anzeigenamens (ohne Beachtung der Groß- und Kleinschreibung) sowohl auf
Twitch als auch auf Kick gelistet, wird nur der Twitch-Cast übernommen. Fehlt
der Anzeigename, wird der Kanalname zum Abgleich verwendet. Bereits gespeicherte
Links werden durch diese Regeln nicht entfernt.

### HLTV-Matchimporte

![HLTV-Matchimport mit lokalem WSB-Proxy](hltv-match-import.png)

In der Administration werden Matchimporte in die Warteschlange gestellt.
WSB_Proxy reserviert pro Durchlauf höchstens einen Auftrag, ruft die HLTV-Seite
mit `curl_cffi` ab und übermittelt sie an die WSB-API, die ein Mitarbeiterkonto
erfordert. Ist der Proxy offline, bleiben Aufträge ausstehend; unterbrochene
Reservierungen können nach fünf Minuten erneut übernommen werden. HTTP-403-
Antworten und andere Abruffehler werden in der Administration angezeigt und
nicht automatisch erneut versucht. `--no_streams` deaktiviert die Matchimporte
nicht. Die Administration bietet eine schreibgeschützte Warteschlangenansicht
mit Statusfiltern, Suche, Zeitstempeln und Links zu einzelnen Ergebnissen.

Fehlt bei einem HLTV-Match der Teamlink eines Gegners, bleibt der Slot leer.
Solange der Proxy läuft, prüft der Server HLTV-Matches frühestens alle
15 Minuten bis 30 Minuten nach der gespeicherten Startzeit:

- Ein eindeutig erkanntes Team wird vor Spielbeginn in einen leeren Slot
  eingetragen, ohne gesetzte Gegner zu überschreiben.
- Eine durch einen HLTV-Countdown bestätigte zukünftige Startzeit verschiebt das
  Match und alle Maps um denselben Zeitabstand. Eine während der Prüfung
  manuell geänderte Match-Startzeit bleibt erhalten.
- Abgesagte Matches, Matches mit deaktivierter HLTV-Synchronisierung und
  Matches mit erfassten Spielständen oder als ungespielt/abgesagt markierten Maps
  werden nicht geprüft.
- Fehlgeschlagene Prüfungen sind in der Warteschlange sichtbar und werden nicht
  automatisch wiederholt; ein erneuter erfolgreicher manueller Import kann die
  Prüfung wieder ermöglichen.

Stelle zuerst die Serveränderungen bereit und führe die Migrationen aus.
Für die Matchprüfungen muss WSB_Proxy laufen; ein neuer Proxy-Build ist für die
serverseitige Startzeitprüfung nicht erforderlich.
