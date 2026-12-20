---
name: wsb-prod-update-and-publish-wsbproxy-from-nzxt
description: Aktualisiert nach ausdrücklichem Auftrag Wannspieltbig.de und erstellt vom Rechner nzxt aus ein geprüftes WSB-Proxy-Release auf GitHub.
---

# Wannspieltbig.de aktualisieren und WSB-Proxy veröffentlichen

Nutze diesen Ablauf für ausdrücklich beauftragte Produktivupdates und/oder
WSB-Proxy-Releases vom Rechner `nzxt` aus. Ein Auftrag für nur einen Teil
autorisiert nicht automatisch den anderen Teil. Serveränderungen, Migrationen,
Neustarts, Commits, Pushes und Veröffentlichungen nur im beauftragten Umfang
ausführen; bei unklarer Tragweite vorher nachfragen.

## Sicherheit und Vorbereitung

- Das Repository ist öffentlich. Zugangsdaten, Tokens, private Hostnamen,
  Benutzernamen, Serverpfade, Konfigurationen und Datenbankinhalte nicht in
  Repository, GitHub-Release, Logs oder Chat übernehmen. Für den konkreten
  Zugang vorhandene private Konfiguration nutzen oder den Nutzer nach
  nicht-geheimen Verbindungsdetails fragen; keine Passwörter erfragen.
- Vor jedem Zugriff Ziel, Benutzer, Checkout, Django-Projektverzeichnis, Python-
  Umgebung, Datenbank und laufenden Dienst **lesend** ermitteln. Die Umgebung
  kann sich seit dem letzten Einsatz geändert haben. `ssh`, `screen -ls`,
  Prozessinformationen, `git status` und `manage.py showmigrations` helfen dabei.
- Lokalen und entfernten Git-Status, Branch, Upstream und Commit prüfen.
  Fremde Änderungen nicht überschreiben. Nicht force-pushen oder Commits
  umschreiben. Bei Abweichungen und unklarem Deployment-Ziel anhalten.
- Relevante Tests und die GitHub-CI für den tatsächlich bereitzustellenden
  Commit prüfen. Bei fehlgeschlagenen Checks nicht ausrollen. Geheimnisse nicht
  in Befehlsargumenten oder öffentlich sichtbaren Ausgaben ausgeben.
- Vor dem Commit die betroffene Dokumentation mit dem tatsächlichen Verhalten
  abgleichen und aktualisieren, insbesondere die Haupt-README und bei
  Proxyänderungen die Proxy-README. Extern sichtbare API-Änderungen mit Datum im
  API-Changelog der Haupt-README ergänzen; neueste Einträge stehen oben.
  Interne Änderungen ohne API-Auswirkung nicht als API-Änderung ausgeben.

## Produktivupdate

1. Zunächst den gewünschten Commit veröffentlichen, wenn Push und Deployment
   beauftragt sind. Auf dem Server fetch ausführen und prüfen, dass der
   vorgesehene Commit exakt dem getesteten Commit entspricht und ein
   Fast-Forward ohne Überschreiben lokaler Änderungen möglich ist. Bestätigen,
   dass der Django-Prozess tatsächlich diesen Checkout verwendet; eine
   bearbeitbare Installation kann vom Projektverzeichnis getrennt sein.
2. Den Zielcommit für die Planung gegebenenfalls in einem getrennten Checkout
   bereitstellen, ohne den laufenden Checkout zu verändern. Sicherstellen,
   dass Django die Migrationsdateien des **Zielcommits** lädt; ein Plan mit
   dem alten Checkout zeigt neue Migrationen nicht. `manage.py check`,
   `showmigrations` und `migrate --plan` mit der produktiven Python-Umgebung
   und den produktiven Projekteinstellungen ausführen. Die gesamte
   Migrationsplanung prüfen, nicht nur eine einzelne App.
   Migrationen und Abhängigkeiten auf Rückwärtskompatibilität mit der laufenden
   und der vorherigen Version prüfen; Reihenfolge und kurze Unterbrechung
   entsprechend planen. Bei einer kompatiblen Erweiterung kann die Migration
   vor dem Codewechsel erfolgen; dafür müssen alle benötigten Migrationsdateien
   aus dem verifizierten Zielcommit verfügbar sein. Andernfalls ein geplantes
   Wartungsfenster wählen. Bei unklarer Kompatibilität anhalten.
3. Vor Schemaänderungen ein zugriffsbeschränktes, datiertes Datenbank-Backup
   erstellen und dessen Lesbarkeit prüfen, etwa bei PostgreSQL mit `pg_dump`
   im Custom-Format und `pg_restore --list`. Die Verbindungseinstellungen
   geschützt bereitstellen; keine Passwörter in der Kommandozeile übergeben.
   Ein lesbares Backup ist noch kein getesteter Restore: Speicherort und
   Wiederherstellungsmöglichkeiten festhalten.
4. Den geprüften Commit ohne Force oder Reset bereitstellen, geplante
   Migrationen ausführen und den Dienst gemäß dem zuvor ermittelten Setup neu
   laden oder neu starten. Läuft Gunicorn in `screen`, die **konkrete**
   Sitzung und den zugehörigen Prozess identifizieren; keine anderen Screens
   beenden. Ein Gunicorn-HUP startet Worker neu, aber nicht den Master oder die
   Screen-Sitzung. Wenn ein vollständiger Neustart verlangt ist, die bestehende
   Sitzung gezielt beenden und mit geprüftem Arbeitsverzeichnis und Startbefehl
   neu starten.
5. Nach dem Neustart Screen, Prozess, Port, Migrationsstatus und Django-Check
   kontrollieren. Öffentliche Website, Admin-Anmeldung, `/api/` und relevante
   Endpunkte sowie betroffene statische Dateien per HTTP prüfen. Falls
   `collectstatic --link` verwendet wird, auch die Ziele der Symlinks prüfen;
   kopierte Links können auf eine alte virtuelle Umgebung zeigen.
6. Bei Fehlern nicht weiter veröffentlichen: Verfügbarkeit wiederherstellen und
   den Nutzer informieren. Einen Rollback nur nach Prüfung der Kompatibilität
   mit dem aktuellen Datenbankschema durchführen; Migrationen oder Daten nicht
   ungeprüft zurücksetzen. Keine alten Umgebungen oder Backups löschen.

## WSB-Proxy bauen und auf GitHub veröffentlichen

1. Feststellen, welcher getestete Commit das Release bilden soll; bei
   serverabhängigen Änderungen zuerst das zugehörige Serverupdate und die
   Migrationen bereitstellen. Auf dem Build-Rechner Linux-Architektur, Python,
   PyInstaller und benötigte Abhängigkeiten prüfen. Keine Pakete ungefragt
   aktualisieren.
2. Releases **und Tags**, einschließlich Entwürfen, prüfen und eine noch freie
   Version nach `JAHR.MONAT.RELEASE-NR` wählen. Bestehende Versionen und Assets
   nicht überschreiben. Die Proxy-[README](../../../csgomatches/apps/README.md)
   mit Version, Buildaufruf und Plattformvoraussetzungen aktualisieren und
   Änderungen bei entsprechender Beauftragung committen und pushen.
3. Aus dem geprüften Quellstand bauen. Beispiel für das aktuelle Build-Schema:

   ```sh
   python -m PyInstaller --onefile --windowed --collect-data random_user_agent \
     --name WSB_Proxy.<VERSION>.bin csgomatches/apps/WSB_Proxy.py
   ```

   `<VERSION>` durch die gewählte Version ersetzen. Build-Artefakte nicht
   versehentlich committen. Das Binary ist plattformabhängig; die benötigte
   glibc-Version der **gebündelten nativen Bibliotheken** ermitteln und im
   Release angeben. Ein auf `nzxt` gebautes älteres Release benötigte glibc
   2.44; diesen Wert für neue Builds nicht ungeprüft übernehmen.
4. Das Binary mit `--help` starten, relevante Änderungen gezielt testen und
   sicherstellen, dass benötigte native Bibliotheken und Daten, insbesondere
   `curl_cffi` und `random_user_agent`, enthalten sind. SHA-256 und Dateigröße
   ermitteln. Keine Testläufe starten, die unbeabsichtigt Produktivdaten
   verändern oder echte Zugangsdaten offenlegen.
   `pyi-archive_viewer` zeigt den Inhalt; `objdump -T` zeigt die benötigten
   `GLIBC_*`-Versionen der undefinierten Symbole (`*UND*`) des Binaries und
   der extrahierten nativen Bibliotheken. Unter Linux kann
   `LD_DEBUG=libs <BINARY> --help` zusätzlich bestätigen, dass der gebündelte
   `curl_cffi`-Wrapper beim Start geladen wird.
5. Mit `gh` einen Release-Entwurf am vollständigen Commit-Hash erstellen und
   das Binary anhängen. Release-Notizen beschreiben Änderungen, Plattform,
   benötigte Serveränderungen und Prüfsumme. Assetname, Größe und von GitHub
   gemeldeten SHA-256 mit dem lokalen Binary vergleichen; erst dann das
   Release veröffentlichen. Anschließend Tag, Zielcommit, Asset und Release-URL
   prüfen und dem Nutzer mitteilen.
6. Ein GitHub-Release aktualisiert keinen laufenden lokalen Proxy. Nur wenn
   beauftragt, den lokalen Proxy separat aktualisieren und neu starten; sonst
   den notwendigen Neustart ausdrücklich erwähnen.
