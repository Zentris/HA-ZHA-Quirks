# Changelog

## 1.0.1 – 2026-11-26
### Behoben
- Die Entität „Temperatur“ zeigte nach kurzer Zeit den NTC-Wert statt der Innentemperatur. Der Sensor meldet
  die NTC-Temperatur zusätzlich auf dem Standard-Cluster 0x0402; diese Reports überschrieben die Innentemperatur
  (DP 1). Der Cluster nimmt jetzt nur noch DP 1 an. Nach dem Update Home Assistant neu starten.

## 1.0.0 – 2026-11-26
### Hinzugefügt
- ZHA-Quirk für HOBEIAN ZG-227ZP (und ZG-227ZH) mit allen aus Zigbee2MQTT bekannten Datenpunkten:
  Temperatur, Luftfeuchte, Batterie, NTC-Temperatur (externer Fühler), NTC-Alarm,
  Temperatureinheit, Messintervall, Kalibrierung (Temperatur, Feuchte, NTC) sowie
  oberer/unterer NTC-Alarmwert.
- `update.sh` (Vorlage 1.1.0) für Installation und Update, README mit Entitätsliste.
