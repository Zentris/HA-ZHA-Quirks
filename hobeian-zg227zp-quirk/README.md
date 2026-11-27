# hobeian-zg227zp-quirk 1.0.1

Custom-ZHA-Quirk für den **HOBEIAN ZG-227ZP** (Temperatur-/Feuchtesensor mit externem NTC-Fühler,
Tuya-MCU, Cluster 0xEF00). Ohne Quirk zeigt ZHA nur die Standardwerte; mit Quirk erscheinen alle
Datenpunkte als Entitäten. Registriert auch für den baugleich geführten Modellnamen **ZG-227ZH**.

> Status: Datenpunkte (DP) aus der Zigbee2MQTT-Definition (zigbee-herdsman-converters, PR #13037)
> übernommen. Gegen zha-quirks 2.5.0 geladen und Skalierung geprüft, **nicht** am echten Gerät getestet.

## Entitäten

| Entität | DP | Typ | Bereich |
|---|---|---|---|
| Temperatur (intern) | 1 | Sensor | °C (Rohwert/10); native 0x0402-Reports des Geräts (= NTC-Wert) werden ignoriert |
| Luftfeuchte | 2 | Sensor | % |
| Batterie | 4 | Sensor | % |
| NTC temperature | 105 | Sensor | °C; unter -40 °C (Gerät sendet -50 °C) = kein Fühler angeschlossen |
| NTC alarm | 14 | Sensor (Diagnose) | Lower_alarm / Upper_alarm / Cancel |
| Temperature unit | 9 | Auswahl | Celsius / Fahrenheit |
| Sampling interval | 6 | Zahl | 5–3600 s |
| Temperature calibration | 23 | Zahl | -2…2 °C |
| Humidity calibration | 24 | Zahl | -30…30 % |
| NTC temperature calibration | 104 | Zahl | -5…5 °C |
| NTC high / low temperature alarm threshold | 10 / 11 | Zahl | -40…130 °C |

## Installation und Update

Das ZIP wird nie direkt ins Zielverzeichnis entpackt, sondern in einen Staging-Ordner:

```bash
unzip hobeian-zg227zp-quirk-1.0.1.zip -d ~/pakete/hobeian-zg227zp-quirk-1.0.1
~/pakete/hobeian-zg227zp-quirk-1.0.1/update.sh -d ~/homeassistant/config/custom_zha_quirks --dry-run
~/pakete/hobeian-zg227zp-quirk-1.0.1/update.sh -d ~/homeassistant/config/custom_zha_quirks
```

Danach `.env` anlegen (`cp .env.example .env`, `APP_DIR` anpassen). Zielbestimmung von update.sh:
`-d` → `APP_DIR` aus `.env` → Skript-/aktueller Ordner (falls installiert) → `~/homeassistant/config/custom_zha_quirks`.

Update: im Installationsordner `./update.sh -z hobeian-zg227zp-quirk-<version>.zip`.
Optionen: `update.sh --help`. Rollback: `update.sh --rollback`. Geschützte Dateien: `.env`.

### In Home Assistant aktivieren
1. In `configuration.yaml` (einmalig):
   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks
   ```
   (`custom_zha_quirks` muss im HA-Container unter diesem Pfad liegen.)
2. Home Assistant neu starten.
3. Gerät in ZHA **neu anlernen** (entfernen und neu koppeln) oder „Neu konfigurieren“. Batterie-
   geräte schlafen: Taste am Sensor drücken, damit Werte ankommen.

## Version abrufen
```bash
./update.sh --version     # Paket- und installierte Version
```
Die Version steht außerdem in `hobeian_zg227zp.py` (`__version__`) und im HA-Log beim Laden.

## Logs ansehen
Das Quirk loggt über den HA-Logger (Start: „hobeian-zg227zp-quirk 1.0.0 geladen“). Stufen ERROR, WARNING, INFO, DEBUG:
```yaml
logger:
  default: warning
  logs:
    custom_zha_quirks.hobeian_zg227zp: debug
    zigpy.zcl: debug        # Rohdaten der Tuya-Datenpunkte
```
Ansehen: HA → Einstellungen → System → Protokolle, oder `docker logs homeassistant | grep -i hobeian`.
update.sh loggt nach journald: `journalctl -t hobeian-zg227zp-quirk-update`.

## Falls das Quirk nicht greift
Prüfen, ob das Gerät sich als `HOBEIAN` / `ZG-227ZP` meldet (ZHA → Gerät → Zigbee-Geräteinfo). Bei
anderem Hersteller-/Modellstring die Zeile `.applies_to(...)` in `hobeian_zg227zp.py` ergänzen und
bitte die Diagnose (JSON) bereitstellen.
