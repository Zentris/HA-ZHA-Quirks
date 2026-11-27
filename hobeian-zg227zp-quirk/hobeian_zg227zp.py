"""ZHA-Quirk für HOBEIAN ZG-227ZP (Temperatur/Feuchte + externer NTC-Fühler).

Tuya-MCU-Gerät (Cluster 0xEF00). Datenpunkte laut zigbee-herdsman-converters
(PR #13037, Zigbee2MQTT >= 2.14.0).

Logging: über den Home-Assistant-Logger steuerbar (Stufen ERROR/WARNING/INFO/DEBUG), z. B.
    logger:
      logs:
        custom_zha_quirks.hobeian_zg227zp: debug
"""

import logging

from zigpy import types as t
from zigpy.zcl import foundation

try:  # zha-quirks >= 2.x (Home Assistant aktuell)
    from zhaquirks.builder import (
        PERCENTAGE,
        EntityPlatform,
        EntityType,
        NumberDeviceClass,
        SensorDeviceClass,
        SensorStateClass,
        UnitOfTemperature,
        UnitOfTime,
    )
except ImportError:  # ältere zha-quirks
    from zigpy.quirks.v2 import EntityPlatform
    from zigpy.quirks.v2.homeassistant import (
        PERCENTAGE,
        EntityType,
        UnitOfTemperature,
        UnitOfTime,
    )
    from zigpy.quirks.v2.homeassistant.number import NumberDeviceClass
    from zigpy.quirks.v2.homeassistant.sensor import SensorDeviceClass, SensorStateClass

try:
    from zhaquirks.const import BatterySize
except ImportError:  # ältere zha-quirks
    from zhaquirks import BatterySize

from zhaquirks.tuya.builder import TuyaQuirkBuilder, TuyaTemperatureMeasurement

__version__ = "1.0.1"
PROJEKT = "hobeian-zg227zp-quirk"

LOGGER = logging.getLogger(__name__)
LOGGER.info("%s %s geladen", PROJEKT, __version__)

READ = foundation.ZCLAttributeAccess.Read


class InternalTemperature(TuyaTemperatureMeasurement):
    """Temperatur-Cluster (0x0402) nur für die Innentemperatur (DP 1).

    Der Sensor meldet auf dem nativen Cluster 0x0402 zusätzlich die NTC-Temperatur
    (derselbe Wert wie DP 105). Diese Reports würden die Innentemperatur ständig
    überschreiben und werden hier verworfen.
    """

    def handle_cluster_general_request(self, hdr, args, *, dst_addressing=None):
        if hdr.command_id == foundation.GeneralCommand.Report_Attributes:
            LOGGER.debug("Nativen 0x0402-Report ignoriert (enthält NTC-Wert): %s", args)
            return
        super().handle_cluster_general_request(hdr, args, dst_addressing=dst_addressing)


class TemperatureUnit(t.enum8):
    """DP 9: Anzeigeeinheit am Gerät."""

    Celsius = 0x00
    Fahrenheit = 0x01


class NtcAlarm(t.enum8):
    """DP 14: Alarmzustand des NTC-Fühlers."""

    Lower_alarm = 0x00
    Upper_alarm = 0x01
    Cancel = 0x02


(
    TuyaQuirkBuilder("HOBEIAN", "ZG-227ZP")
    .applies_to("HOBEIAN", "ZG-227ZH")  # gleiche Definition in Zigbee2MQTT
    # --- Messwerte -----------------------------------------------------------
    .tuya_temperature(dp_id=1, scale=10, temp_cfg=InternalTemperature)  # DP1 Innentemperatur, 0,1 °C
    .tuya_humidity(dp_id=2, scale=100)  # DP2 Feuchte, ganze %
    .tuya_battery(dp_id=4, battery_type=BatterySize.CR2032, battery_qty=1)  # DP4
    .tuya_sensor(  # DP105 externer NTC-Fühler, 0,1 °C (< -40 °C = kein Fühler)
        dp_id=105,
        attribute_name="ntc_temperature",
        type=t.int32s,
        divisor=10,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
        fallback_name="NTC temperature",
        translation_key="ntc_temperature",
    )
    .tuya_enum(  # DP14 NTC-Alarm (nur lesend)
        dp_id=14,
        attribute_name="ntc_alarm",
        enum_class=NtcAlarm,
        access=READ,
        entity_platform=EntityPlatform.SENSOR,
        entity_type=EntityType.DIAGNOSTIC,
        fallback_name="NTC alarm",
        translation_key="ntc_alarm",
    )
    # --- Einstellungen -------------------------------------------------------
    .tuya_enum(  # DP9 Temperatureinheit
        dp_id=9,
        attribute_name="temperature_unit",
        enum_class=TemperatureUnit,
        fallback_name="Temperature unit",
        translation_key="temperature_unit",
    )
    .tuya_number(  # DP6 Messintervall
        dp_id=6,
        type=t.uint16_t,
        attribute_name="temperature_sampling",
        min_value=5,
        max_value=3600,
        step=1,
        unit=UnitOfTime.SECONDS,
        fallback_name="Sampling interval",
        translation_key="temperature_sampling",
    )
    .tuya_number(  # DP23 Kalibrierung Temperatur
        dp_id=23,
        type=t.int32s,
        attribute_name="temperature_calibration",
        multiplier=0.1,
        min_value=-2,
        max_value=2,
        step=0.1,
        unit=UnitOfTemperature.CELSIUS,
        device_class=NumberDeviceClass.TEMPERATURE,
        fallback_name="Temperature calibration",
        translation_key="temperature_calibration",
    )
    .tuya_number(  # DP24 Kalibrierung Feuchte
        dp_id=24,
        type=t.int32s,
        attribute_name="humidity_calibration",
        min_value=-30,
        max_value=30,
        step=1,
        unit=PERCENTAGE,
        fallback_name="Humidity calibration",
        translation_key="humidity_calibration",
    )
    .tuya_number(  # DP104 Kalibrierung NTC
        dp_id=104,
        type=t.int32s,
        attribute_name="ntc_temperature_calibration",
        multiplier=0.1,
        min_value=-5,
        max_value=5,
        step=0.1,
        unit=UnitOfTemperature.CELSIUS,
        device_class=NumberDeviceClass.TEMPERATURE,
        fallback_name="NTC temperature calibration",
        translation_key="ntc_temperature_calibration",
    )
    .tuya_number(  # DP10 oberer NTC-Alarmwert
        dp_id=10,
        type=t.int32s,
        attribute_name="ntc_high_temp_alarm_threshold",
        multiplier=0.1,
        min_value=-40,
        max_value=130,
        step=0.1,
        unit=UnitOfTemperature.CELSIUS,
        device_class=NumberDeviceClass.TEMPERATURE,
        fallback_name="NTC high temperature alarm threshold",
        translation_key="ntc_high_temp_alarm_threshold",
    )
    .tuya_number(  # DP11 unterer NTC-Alarmwert
        dp_id=11,
        type=t.int32s,
        attribute_name="ntc_low_temp_alarm_threshold",
        multiplier=0.1,
        min_value=-40,
        max_value=130,
        step=0.1,
        unit=UnitOfTemperature.CELSIUS,
        device_class=NumberDeviceClass.TEMPERATURE,
        fallback_name="NTC low temperature alarm threshold",
        translation_key="ntc_low_temp_alarm_threshold",
    )
    .skip_configuration()
    .add_to_registry()
)
