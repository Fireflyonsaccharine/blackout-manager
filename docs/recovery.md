# Wiederanlauf – Ist-Stand und offene Maßnahme

## Bestandsaufnahme 2026-12-08

Alle vier Container (meter-ai, paperless, paperless-db, paperless-redis) verwenden laut docker inspect die Restart-Policy unless-stopped.

Der bestehende server-graceful-shutdown.service stoppt die Container explizit mit docker compose stop. Explizit gestoppte Container mit unless-stopped werden nach einem Docker-Neustart nicht automatisch wieder gestartet. Der derzeitige ExecStart=/bin/true stellt keinen Wiederanlauf sicher.

## Geplante Abhilfe (noch nicht umgesetzt)

- Restart-Policy beibehalten.
- Kontrollierten Start der Compose-Projekte über systemd vorsehen; Abhängigkeiten und Startfehler berücksichtigen.
- Paperless inklusive Datenbank und Redis über /opt/paperless/compose.yaml starten; Meter AI über /opt/meter-ai/compose.yaml.
- Dienstzustand, Containerstatus und Anwendungsbereitschaft nach dem Start prüfen.
- Automatisches Einschalten des Ubuntu-Rechners nach Netzrückkehr separat prüfen (Firmware/Hardware).
- Keine produktiven Neustarts oder Abschalttests ohne Freigabe.

Die tatsächliche Wiederanlauffähigkeit ist noch nicht bestätigt. Die Bestandsaufnahme ist abgeschlossen; die Behebung bleibt offen.

## Umsetzung 2026-12-08

Startup-Drop-in unter ubuntu/systemd/server-graceful-shutdown.service.d/startup.conf eingerichtet. systemd daemon-reload und statische Prüfung erfolgt; beide Startbefehle und vier Stopbefehle vorhanden. Dienst active (exited), enabled. Alle vier Container laufen, Paperless, PostgreSQL und Redis healthy. Keine Dienste neu gestartet. Tatsächlicher Wiederanlauf und automatisches Einschalten nach Netzrückkehr bleiben ungetestet.
