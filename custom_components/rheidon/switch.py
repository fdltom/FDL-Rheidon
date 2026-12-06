"""Interrupteur : démarrer / arrêter la charge."""
from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import RheidonEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([RheidonChargingSwitch(coordinator)])


class RheidonChargingSwitch(RheidonEntity, SwitchEntity):
    _attr_translation_key = "charging"
    _attr_name = "Charge"
    _attr_icon = "mdi:ev-station"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "charging_switch")

    @property
    def is_on(self) -> bool:
        return self.device.get("chargingState") in (1, "1", True)

    async def async_turn_on(self, **kwargs) -> None:
        await self.hass.async_add_executor_job(self.coordinator.client.start_charging)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs) -> None:
        await self.hass.async_add_executor_job(self.coordinator.client.stop_charging)
        await self.coordinator.async_request_refresh()
