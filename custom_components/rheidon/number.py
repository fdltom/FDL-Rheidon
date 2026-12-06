"""Réglage de l'ampérage de charge (6–32 A).

La borne ne remonte pas la consigne de courant ; l'entité est donc optimiste :
elle mémorise la dernière valeur envoyée (restaurée au redémarrage).
"""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode, RestoreNumber
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CURRENT_MAX, CURRENT_MIN, DEFAULT_CURRENT, DOMAIN
from .entity import RheidonEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([RheidonCurrentNumber(coordinator)])


class RheidonCurrentNumber(RheidonEntity, RestoreNumber, NumberEntity):
    _attr_translation_key = "charge_current"
    _attr_name = "Ampérage de charge"
    _attr_icon = "mdi:current-ac"
    _attr_native_min_value = CURRENT_MIN
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfElectricCurrent.AMPERE
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "charge_current")
        # Max et valeur initiale configurés à l'installation.
        self._attr_native_max_value = getattr(
            coordinator, "max_current", CURRENT_MAX
        ) or CURRENT_MAX
        self._value: float = getattr(
            coordinator, "default_current", DEFAULT_CURRENT
        ) or DEFAULT_CURRENT

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last is not None and last.native_value is not None:
            self._value = last.native_value

    @property
    def native_value(self) -> float:
        return self._value

    async def async_set_native_value(self, value: float) -> None:
        amps = int(value)
        await self.hass.async_add_executor_job(
            self.coordinator.client.set_current, amps
        )
        self._value = amps
        self.async_write_ha_state()
