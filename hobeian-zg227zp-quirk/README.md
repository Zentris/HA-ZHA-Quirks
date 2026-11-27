# hobeian-zg227zp-quirk

Custom-ZHA-Quirk für den **HOBEIAN ZG-227ZP** (Temperatur-/Feuchtesensor mit externem NTC-Fühler,
Tuya-MCU, Cluster 0xEF00). Ohne Quirk zeigt ZHA nur die Standardwerte; mit Quirk erscheinen alle
Datenpunkte als Entitäten. Registriert auch für den baugleich geführten Modellnamen **ZG-227ZH**.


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


### In Home Assistant aktivieren
1. In `configuration.yaml` (einmalig):
   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks
   ```
   (`custom_zha_quirks` muss im HA-Container unter diesem Pfad liegen.)
2. Home Assistant neu starten.
3. Gerät in ZHA **neu anlernen** (entfernen und neu koppeln) oder „Neu konfigurieren“. Batteriegeräte schlafen: Taste am Sensor drücken, damit Werte ankommen.

----

## Logs ansehen
Das Quirk loggt über den HA-Logger (Start: „hobeian-zg227zp-quirk“). Stufen ERROR, WARNING, INFO, DEBUG:
```yaml
logger:
  default: warning
  logs:
    custom_zha_quirks.hobeian_zg227zp: debug
    zigpy.zcl: debug        # Rohdaten der Tuya-Datenpunkte
```

###Fehlersuche mit
```
logger:
  default: warning
  logs:
    custom_zha_quirks.hobeian_zg227zp: debug
    zhaquirks.tuya: debug
    zigpy.zcl: debug
```

**Ansehen**: HA → Einstellungen → System → Protokolle

oder 
```
docker logs homeassistant | grep -i hobeian
docker logs homeassistant | grep -i 0xFAB3`
```


**(!) Wenn alles funktioniert, Rückbau auf "INFO" oder auskommentieren/löschen**

----

## Falls das Quirk nicht greift
Prüfen, ob das Gerät sich als `HOBEIAN` / `ZG-227ZP` meldet (ZHA → Gerät → Zigbee-Geräteinfo). Bei
anderem Hersteller-/Modellstring die Zeile `.applies_to(...)` in `hobeian_zg227zp.py` ergänzen und
bitte die Diagnose (JSON) bereitstellen.

----
## Ausgabe in HA mit ZHA Quirk

![HA-ZHA-PIC-1](HA-ZHA-PIC-1.png)
