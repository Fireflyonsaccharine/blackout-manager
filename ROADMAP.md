# Roadmap – Blackout Manager

## Phase 0 – Bestandsaufnahme
- [x] Eigenständiges Repository und Dokumentation
- [x] Beide produktiven YAML-Exporte unverändert als Referenz archiviert
- [x] Ubuntu-Abschaltkonfiguration dokumentiert
- [x] HA-REST-Sensoren des /system-Endpunkts aus produktiver configuration.yaml archiviert
- [x] Monitoring-API aus produktivem Quellcode archiviert
- [x] Ubuntu-Konfiguration und systemd-Dienstdefinitionen mit Ist-Stand abgeglichen und archiviert (UPower ohne Herstellerkommentare)
- [x] Wiederanlauf dokumentiert; alle vier Docker-Container verwenden unless-stopped

## Offene Infrastrukturmaßnahme
- [x] Kontrollierten Docker-Wiederanlauf konfigurieren und statisch prüfen (siehe docs/recovery.md)
- [ ] Tatsächlichen Docker-Wiederanlauf bei geplantem Neustart testen
- [ ] Automatisches Einschalten nach Netzrückkehr prüfen

## Phase 1 – Eigenständiges HA-Backend (0.1.0 geplant)
- [ ] Custom Integration blackout_manager mit Config Flow und Optionen
- [ ] Permanente Überwachung unabhängig von Living Energy und geöffneten Dashboards
- [ ] Betriebszustände Bereitschaft, Blackout und getrennte Simulation
- [ ] APC-Netzstatus, Akkustand und Laufzeit; Ubuntu-Akku, Netzteil und Erreichbarkeit
- [ ] Bestehende Notstromlogik migrieren: Backup bei 30 %, NAS bei 20 %, HA bei 10 % (Originaltrigger below 31/21/11)
- [ ] Ubuntu-Warnungen 50/40/30 %, lokale UPower-Abschaltung bleibt unabhängig
- [ ] Push-Meldungen und Statusintervall (Standard 5 Minuten)
- [ ] TaskCenter Security Incident, Journal, Abschluss und Wiederanlauf
- [ ] Persistenter Ereignisstatus, Neustart-Reconciliation, Deduplizierung, Fehlerisolation
- [ ] Fehlende Sensorwerte sicher behandeln; Netzstatus vor Abschaltung erneut prüfen
- [ ] Konfigurierbare Entitäten, Schwellen, Empfänger und Intervalle
- [ ] Eigene Status-, Bereitschafts- und Versionsentitäten

## Phase 2 – Frontend und Living Energy
- [ ] Blackout-Anzeige aus Living Energy als eigenes JS-Modul extrahieren
- [ ] Bestehende Optik, Position oberhalb des Hauses und Bedienung erhalten
- [ ] Automatische Einblendung bei Blackout; manuelle Einblendung im Normalbetrieb über bestehende Bedienung
- [ ] Eigenständige Nutzung auf anderen Dashboards ermöglichen
- [ ] Simulation strikt von produktiven Aktionen trennen
- [ ] Eigene Versionsanzeige; Living Energy bleibt unabhängig versioniert
- [ ] Fehlendes Modul darf Living Energy nicht unbrauchbar machen

## Phase 3 – Tests und Migration
- [ ] Unit- und Integrationstests mit simulierten Zuständen und gemockten Diensten
- [ ] Schwellenübersprünge, Neustarts, Sensorverlust, Stromrückkehr und doppelte Ereignisse testen
- [ ] Backup-, Ticket- und Benachrichtigungsfehler dürfen notwendige Abschaltungen nicht blockieren
- [ ] Beobachtungsmodus ohne produktive Aktionen neben bestehenden Automationen testen
- [ ] Kontrollierter Wechsel: alte Automationen deaktivieren, neue Logik aktivieren; keine doppelte Ausführung
- [ ] Rückfallplan: neue Logik deaktivieren und alte Automationen wieder aktivieren
- [ ] Erst nach bestätigter Migration alten Blackout-Code aus Living Energy entfernen
- [ ] Keine realen Abschalttests ohne ausdrückliche Freigabe

## Phase 4 – AUM
- [ ] Eigenes Release-Manifest, Update-Entität und getrennte Versionierung
- [ ] Staging, Integritätsprüfung, Rollback und Kompatibilität mit Living Energy
- [ ] Sicherheitsrelevante Updates nur nach Freigabe; keine Updates während eines aktiven Blackouts

## Phase 5 – Acoustic Alert (Version offen)
- [ ] Jabra Speak 510 USB-Audio unter HAOS und USV-Strombedarf prüfen
- [ ] Lokale internetunabhängige Warntöne und Entwarnung
- [ ] Tageszeitabhängige Lautstärke und Ruhezeiten; nachts dezente Signale
- [ ] Optionale lokale Piper-Ansagen tagsüber
- [ ] Lautsprechertest und Stummschaltung
- [ ] Simulation ohne echte Notfallmaßnahmen

Versionszuordnungen sind Planung, keine Freigabe. Die archivierten YAML-Dateien bleiben unverändert als Migrationsreferenz erhalten.
