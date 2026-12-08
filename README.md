# Blackout Manager

Eigenständiges Notstrommanagement für Home Assistant und Ubuntu. Die Anzeige bleibt oberhalb des Hauses in Living Energy, künftig als separat versioniertes Modul.

## Bestand
- APC-USV: Backup, NAS- und HA-Abschaltung.
- Ubuntu: autonome Abschaltung bei 30 % internem Akku mittels UPower.
- TaskCenter: Incident und Ereignisjournal.
- Living Energy 1.1.2: Visualisierung und Simulation.

Die beiden bereitgestellten produktiven HA-YAML-Exporte sind unter `home-assistant/automations/` archiviert. Das geplante Python-Backend arbeitet unabhängig von Living Energy; die Anzeige bleibt dort oberhalb des Hauses und ist auch manuell im Normalbetrieb aufrufbar. Kein echter Stromausfall- oder Shutdown-Test durchgeführt.
