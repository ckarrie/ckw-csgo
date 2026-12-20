# Mitwirken
Du kannst den Code gerne weiterentwickeln und Pull Requests erstellen.

# Mitwirkende
Vielen Dank an
- iaN [@ifalatik](https://github.com/ifalatik) für die laufende Pflege des Projekts.

## Betrieb und Releases

Für beauftragte Produktivupdates und WSB-Proxy-Releases vom Rechner `nzxt`
gibt es den [Repository-Skill](.github/skills/wsb-prod-update-and-publish-wsbproxy-from-nzxt/SKILL.md).
Konkrete Zugangs- und Umgebungsdaten gehören nicht in dieses öffentliche Repository.

## Entwicklung

### 1. Virtuelle Python-Umgebung erstellen und aktivieren

Die CI testet Python 3.11 und 3.14. Python 3.12 und 3.13 werden derzeit nicht
automatisch getestet.

```shell
python3 -m venv wannspieltbig_dev
cd wannspieltbig_dev
source bin/activate
```

### 2. Abhängigkeiten installieren
```shell
sudo apt-get install memcached
mkdir src
cd src
git clone https://github.com/ckarrie/ckw-csgo/
pip install -r ckw-csgo/requirements.txt
# csgomatches im bearbeitbaren Modus installieren
pip install -e ckw-csgo
```

### 3. Lokales Django-Projekt einrichten
```shell
django-admin startproject wsb
cd wsb/
mkdir wsb/static
nano wsb/wsb/settings.py
```

```python
# Ändern
ALLOWED_HOSTS = ['*']

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.memcached.PyMemcacheCache",
        "LOCATION": "127.0.0.1:11211",
    }
}

INSTALLED_APPS = [
    'csgomatches',           # Vor admin, damit Admin-Template-Overrides greifen
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',  # Hinzufügen
    'django_filters',        # Hinzufügen
    'rest_framework',        # Hinzufügen
]

ROOT_URLCONF = 'csgomatches.urls'

LANGUAGE_CODE = 'de'

TIME_ZONE = 'Europe/Berlin'

USE_I18N = True

USE_L10N = True

USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = '/home/christian/workspace/venvs/wannspieltbig_dev/wsb/static'  # An den lokalen Ordner anpassen
```

### 4. Datenbank einrichten und statische Dateien verknüpfen

```shell
python wsb/manage.py migrate
python wsb/manage.py collectstatic -l
```

### 5. Initialdaten hinzufügen

```shell
python wsb/manage.py shell
```

```python
# Aktuelle Website
from django.contrib.sites.models import Site
Site.objects.filter(pk=1).update(domain='0.0.0.0', name='Lokale Entwicklung')

# Team BIG hinzufügen
from csgomatches.models import Team
Team(name='BIG').save()

# Administrationsbenutzer hinzufügen
from django.contrib.auth.models import User
User.objects.create_superuser(username="devuser", password="devuser", email="example@example.com")
```

### 6. Entwicklungsserver starten
```shell
python wsb/manage.py runserver 0.0.0.0:9001
```
Im Browser öffnen:
- Oberfläche: http://127.0.0.1:9001
- Django-Administration: http://127.0.0.1:9001/admin/

Die Matchliste lässt sich nach Spiel filtern. Wenn vorhanden, wird das Spiel aus
Aufstellung A verwendet, ansonsten das aus Aufstellung B.

## API-Dokumentation für externe Dienste

Die REST-API ist unter `<basis-url>/api/` erreichbar (zum Beispiel
`https://wannspieltbig.de/api/`). Sie ist derzeit **nicht versioniert**; die
Routen haben daher kein `/v1/`-Präfix. Die API-Startseite listet die verfügbaren
Ressourcen. Antworten und Anfragekörper werden als JSON übertragen. Listen
werden bei paginierten Endpunkten mit `count`, `next`, `previous` und `results`
ausgeliefert. Die Seitengröße beträgt standardmäßig 20 und maximal 50; `limit`
und `offset` steuern die Seitennavigation. Für JSON-Anfragen `Accept:
application/json` und bei JSON-Schreibanfragen `Content-Type:
application/json` setzen. `/fpl/` liefert eine nicht paginierte Liste.

### Öffentliche Lese-Endpunkte

| Route | Methoden | Beschreibung |
| --- | --- | --- |
| `/team/` und `/team/{id}/` | `GET` | Teams |
| `/tournament/` und `/tournament/{id}/` | `GET` | Turniere |
| `/lineup/` und `/lineup/{id}/` | `GET` | Teamaufstellungen einschließlich Spieler und Rollen |
| `/match_all/` und `/match_all/{id}/` | `GET` | Alle gespeicherten Matches |
| `/match_upcoming/` und `/match_upcoming/{id}/` | `GET` | Matches ab dem Vortag sowie kommende Matches |
| `/match_livescore/` | `GET`, `POST` | HLTV-Livescores |
| `/match_livescore/{hltv_match_id}/` | `GET` | HLTV-Livescore für eine HLTV-Match-ID |
| `/fpl/` | `GET` | Aktuelle FACEIT-Pro-League-Matches |

Die Matchlisten unterstützen bei `/match_upcoming/` die Filterparameter
`team` (Teamname, ohne Beachtung der Groß-/Kleinschreibung) und `game`
(Kurzname des Spiels, zum Beispiel `cs`). `match_livescore/` akzeptiert beim
Anlegen eines Livescore-Abrufs `{"hltv_match_id": 2400722}`. Die Antwort enthält
die Teamnamen und -IDs, `maps` mit Mapnamen, Scores und Mapnummern sowie
`team_id_to_name` und `name_to_team_id`. Ist das Match bereits in der lokalen
Datenbank vorhanden, enthält die Antwort außerdem `api_match_url`.

Teamobjekte enthalten `id`, `name`, `name_long`, `name_alt` und `hltv_id`;
Turnierobjekte enthalten `id`, `name` und `name_alt`. Aufstellungen enthalten
`id`, `team`, `team_logo_url`, `active_from` und `players`. Jeder Eintrag in
`players` enthält `player.ingame_name` und, sofern gesetzt, `role.name`.

Matchobjekte enthalten unter anderem `id`, `tournament`, `lineup_a`, `lineup_b`,
`slug`, `bestof`, `game`, `first_map_at`, `last_map_end`, `cancelled`,
`hltv_match_id`, `esea_match_id`, `livescore_url`, `html_detail_url`,
`matchmaps`, `block_voice_channel`, `block_voice_channel_display`, `has_ended`
und `streams`. Team-, Turnier-, Aufstellungs- und Mapdaten sind verschachtelte
Objekte. Ist eine Aufstellung noch nicht bekannt, kann `lineup_a` bzw.
`lineup_b` `null` sein. `streams` enthält nur Cast-Links; jedes Element hat
`id`, `url`, `title`, `flag`, `platform` und `channel_name`.

### Geschützte Integrations-Endpunkte

Die folgenden Routen sind für Proxy-/Integrationsdienste vorgesehen und
erfordern HTTP Basic Authentication mit einem aktiven Django-Benutzerkonto,
für das `is_staff=True` gesetzt ist. Ohne Berechtigung antwortet die API mit
`401` oder `403`.

| Route | Methoden | Beschreibung |
| --- | --- | --- |
| `/matchmap_update/{matchmap_id}/` | `GET`, `PUT`, `PATCH` | Mapdaten eines Matches lesen und aktualisieren |
| `/match_streams/{match_id}/` | `GET`, `PUT`, `PATCH` | Cast-Links eines Matches lesen und ergänzen |
| `/hltv_import/claim/` | `POST` | Einen HLTV-Importauftrag reservieren |
| `/hltv_import/{job_id}/finish/` | `POST` | Ergebnis eines reservierten HLTV-Imports übermitteln |

Für `matchmap_update` sind `map_nr`, `rounds_won_team_a`,
`rounds_won_team_b`, `unplayed` und `played_map_name` verfügbar. Der Wert von
`played_map_name` wird ohne Beachtung der Groß-/Kleinschreibung mit dem
CS-Mapnamen abgeglichen.

`match_streams` erwartet beim Aktualisieren beispielsweise:

```json
{
  "streams": [
    {
      "url": "https://twitch.tv/example",
      "country": "de",
      "title": "Deutscher Cast"
    }
  ]
}
```

`url` ist erforderlich; `country` und `title` sind optional. Ein Update ergänzt
neue Cast-Links, lässt vorhandene Einträge unverändert und überspringt URLs, die
bereits vorhanden sind. Es löscht keine Links. Die Antwort enthält `id` und die
vollständige aktuelle `streams`-Liste. `country` wird auf einen gespeicherten
Flaggennamen abgebildet: Für HLTV-„Other“ (`world`) ist `flag` bei neu
angelegten Links `nasa-of-the-earth`; bestehende Links bleiben unverändert.
Fehlende oder unbekannte Ländercodes erhalten die Standardflagge `eu`.

Die Auswahl nach DE, EN, „Other“ und weiteren Ländern außer RU erfolgt im
WSB-Proxy **vor** dem API-Aufruf, nicht im Endpunkt selbst. Andere Clients
müssen eine gewünschte Filterung selbst vornehmen.

#### HLTV-Import-Warteschlange

Importaufträge werden in der Django-Administration angelegt. Für HLTV-Matches
kann der Server außerdem automatische Prüfaufträge für Startzeit und Gegner
erzeugen. Der Proxy fragt `POST /hltv_import/claim/` ab. Gibt es einen Auftrag,
lautet die Antwort beispielsweise:

```json
{
  "job": {
    "id": 123,
    "hltv_match_id": "2400722",
    "token": "claim-token"
  }
}
```

Gibt es nichts abzuholen, ist `job` gleich `null`. Ein Auftrag, der länger als
fünf Minuten nicht abgeschlossen wurde, kann erneut reserviert werden; dabei
wird ein neues Token ausgegeben. Automatische Prüfaufträge haben dasselbe
Antwortformat wie Importaufträge und werden auf die gleiche Weise verarbeitet;
das Format enthält keine Unterscheidung des Auftragstyps. Der Proxy sendet
danach genau eines der folgenden Ergebnisse an
`POST /hltv_import/{job_id}/finish/`:

```json
{"token": "claim-token", "html": "<HTML der HLTV-Matchseite>"}
```

oder

```json
{"token": "claim-token", "error": "Fehler beim Abruf der HLTV-Seite"}
```

`html` ist auf 1.500.000 Zeichen und `error` auf 1.000 Zeichen begrenzt. Die
Antwort enthält `status` (`completed` oder `failed`) und `error`. Ein fehlendes
oder ungültig formatiertes Token führt zu `400 Bad Request`, ein nicht mehr
gültiges Token zu `409 Conflict`; unbekannte Aufträge führen zu `404 Not Found`.
Pro HLTV-Match-ID kann jeweils nur ein Auftrag ausstehend oder in Bearbeitung
sein.

Für die automatischen Matchprüfungen gilt:

- Sie prüfen Matches mit HLTV-ID und aktivierter HLTV-Synchronisierung bis
  30 Minuten nach der gespeicherten Startzeit. Abgesagte Matches und Matches mit
  erfassten Spielständen oder als ungespielt/abgesagt markierten Maps werden
  ausgelassen.
- Sie werden nur erzeugt, wenn keine anderen Aufträge zur Bearbeitung anstehen.
  Existiert bereits ein Auftrag zur HLTV-ID, erfolgt sie frühestens 15 Minuten
  nach dessen letzter Aktualisierung; der Zeitpunkt hängt vom Proxy-Polling ab.
- Bestätigt HLTV eine neue zukünftige Startzeit mit einem Countdown, werden
  Match und Maps um denselben Zeitabstand verschoben. Wurde die Match-Startzeit
  seit der Reservierung manuell geändert, bleibt sie unverändert.
- Ein eindeutig identifizierter Gegner wird nur in einen noch leeren Slot
  vor Spielbeginn eingetragen.
- `completed` bedeutet, dass die Prüfung abgeschlossen wurde, nicht zwingend,
  dass sich Startzeit oder Gegner geändert haben.
- Fehlgeschlagene Prüfungen stoppen die automatischen Wiederholungen; ein
  erfolgreicher manueller Import kann sie wieder ermöglichen.

### API-Changelog

Die API besitzt derzeit keine getrennten Versionsnummern. Die folgenden
Einträge bilden die extern sichtbaren Änderungen seit Einführung der API ab.
Interne Refactorings ohne Änderung des API-Vertrags sind nicht aufgeführt.

| Datum | Änderung |
| --- | --- |
| 2026-12-20 | Automatische HLTV-Prüfungen berücksichtigen Spielverschiebungen bis 30 Minuten nach der gespeicherten Startzeit. Eine bestätigte neue Startzeit verschiebt `first_map_at` und die `matchmaps`-Startzeiten gemeinsam. |
| 2026-12-20 | Importierte Matches können einen unbekannten Gegner als `null` enthalten. `claim/` liefert zusätzlich automatische Gegnerprüfungen im bestehenden Auftragsformat; `finish/` ergänzt einen eindeutig erkannten Gegner vor Spielbeginn. |
| 2026-12-20 | Neue Cast-Links mit `country: world` erhalten die Flagge `nasa-of-the-earth` statt `en`; vorhandene Links bleiben unverändert. |
| 2026-12-04 | Asynchronen HLTV-Import ergänzt: Proxy kann Aufträge über `claim/` reservieren und das Ergebnis über `finish/` mit Claim-Token melden. |
| 2026-12-02 | Cast-Link-Synchronisierung über `match_streams/` ergänzt. Cast-Links werden in Matchantworten unter `streams` ausgegeben; Updates ergänzen neue URLs, ohne vorhandene Links zu ersetzen. |
| 2026-02-13 | Korrektur der Verarbeitung von `played_map_name` beim Matchmap-Update; der übermittelte Mapname wird nun dem richtigen Serializer-Feld zugeordnet. |
| 2026-02-04 | `/match_upcoming/` unterstützt Filter `team` und `game`. `team` sucht ohne Beachtung der Groß-/Kleinschreibung auf beiden Teamseiten; `game` filtert nach Spielkurznamen. `played_map_name` wird zusätzlich lesbar ausgegeben. |
| 2026-01-29 | `/match_upcoming/` schließt nun auch Matches ein, deren Startzeit bis zu 24 Stunden zurückliegt. Das Matchmap-Update erhielt die Felder `unplayed` und `played_map_name`, um ungespielte Maps und Mapnamen zu synchronisieren. |
| 2026-01-26 | Matchantworten um `esea_match_id` erweitert. |
| 2026-01-24 | Teamobjekte enthalten nun `hltv_id`; Mapobjekte in Matchantworten enthalten `map_nr`; Matchobjekte enthalten `has_ended`. |
| 2025-09-15 | Matchantworten um `game` erweitert; der Wert ist der Kurzname des Spiels. |
| 2025-09-08 | Matchantworten um `block_voice_channel` und die lesbare Anzeige `block_voice_channel_display` erweitert. |
| 2020-01-30 | `/fpl/` ergänzt: aktuelle FACEIT-Pro-League-Matches mit Spielern, Streams, Matchraum und weiteren Match-/Hub-Daten. |
| 2020-01-06 | Geschützte Route `/matchmap_update/{id}/` für externe Score-Synchronisierung hinzugefügt. Nur HTTP Basic Authentication mit Staff-Konto; zunächst aktualisierbar waren Mapnummer und Rundestände. |
| 2019-11-22 | REST-API unter `/api/` eingeführt: öffentliche Ressourcen für Teams, Turniere, Aufstellungen und Matches sowie HLTV-Livescores. Listen unterstützen Limit-/Offset-Paginierung (Standard 20, Maximum 50). |
| 2019-11-22 | Matchantworten um `livescore_url` und `html_detail_url` ergänzt; HLTV-Livescores können auf ein vorhandenes API-Match mit `api_match_url` verweisen. `livescore_url` bleibt leer, wenn keine HLTV-Match-ID hinterlegt ist. |

### HLTV-Matchimport

Über **Aus HLTV-Link erstellen** in der Django-Administration wird ein Auftrag
angelegt, den WSB_Proxy abruft und verarbeitet. Der Status ist dort einsehbar;
offline bleibende Aufträge warten, fehlgeschlagene lassen sich erneut starten.
Teams werden zuerst per HLTV-ID, danach über exakte Namensübereinstimmung
zugeordnet. Mehrdeutige Zuordnungen brechen den Import ab; vorhandene Matches
behalten beim erneuten Import ihre gesetzten Gegner. Fehlende Links und Maps
können ergänzt werden.

Für den Betrieb sind Django-Migrationen und ein Neustart des aktualisierten
Proxys erforderlich. `curl_cffi` wird benötigt; HLTV kann Anfragen mit HTTP 403
ablehnen. Weitere Informationen stehen in der
[WSB_Proxy-Dokumentation](csgomatches/apps/README.md).
