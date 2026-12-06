"""Capteurs de télémétrie de la borne."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, STATUS_LABELS
from .entity import RheidonEntity


@dataclass(frozen=True, kw_only=True)
class RheidonSensorDesc(SensorEntityDescription):
    value: Callable[[dict], object] | None = None


SENSORS: tuple[RheidonSensorDesc, ...] = (
    RheidonSensorDesc(
        key="power",
        translation_key="power",
        name="Puissance",
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: d.get("power"),
    ),
    RheidonSensorDesc(
        key="voltage",
        translation_key="voltage",
        name="Tension",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda d: d.get("voltage"),
    ),
    RheidonSensorDesc(
        key="energy",
        translation_key="energy",
        name="Énergie",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value=lambda d: d.get("electricity"),
    ),
    RheidonSensorDesc(
        key="status",
        translation_key="status",
        name="Statut",
        icon="mdi:ev-station",
        value=lambda d: STATUS_LABELS.get(
            d.get("status") if isinstance(d.get("status"), int) else -99,
            str(d.get("status")),
        ),
    ),
    RheidonSensorDesc(
        key="last_report",
        translation_key="last_report",
        name="Dernière connexion",
        icon="mdi:clock-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: d.get("lastReportTime"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(RheidonSensor(coordinator, d) for d in SENSORS)


class RheidonSensor(RheidonEntity, SensorEntity):
    entity_description: RheidonSensorDesc

    def __init__(self, coordinator, description: RheidonSensorDesc) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self):
        return self.entity_description.value(self.device)
