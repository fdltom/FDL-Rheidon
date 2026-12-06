"""Capteurs binaires : en ligne, en charge."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import RheidonEntity


@dataclass(frozen=True, kw_only=True)
class RheidonBinaryDesc(BinarySensorEntityDescription):
    value: Callable[[dict], bool] | None = None


BINARY_SENSORS: tuple[RheidonBinaryDesc, ...] = (
    RheidonBinaryDesc(
        key="online",
        translation_key="online",
        name="En ligne",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value=lambda d: bool(d.get("online")),
    ),
    RheidonBinaryDesc(
        key="charging",
        translation_key="charging",
        name="En charge",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        value=lambda d: d.get("chargingState") in (1, "1", True),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(RheidonBinarySensor(coordinator, d) for d in BINARY_SENSORS)


class RheidonBinarySensor(RheidonEntity, BinarySensorEntity):
    entity_description: RheidonBinaryDesc

    def __init__(self, coordinator, description: RheidonBinaryDesc) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        return bool(self.entity_description.value(self.device))
