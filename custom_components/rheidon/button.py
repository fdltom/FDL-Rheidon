"""Boutons d'action : verrou pistolet, antivol."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import RheidonClient
from .const import DOMAIN
from .entity import RheidonEntity


@dataclass(frozen=True, kw_only=True)
class RheidonButtonDesc(ButtonEntityDescription):
    action: Callable[[RheidonClient], bool] | None = None


BUTTONS: tuple[RheidonButtonDesc, ...] = (
    RheidonButtonDesc(
        key="lock_gun",
        translation_key="lock_gun",
        name="Verrou pistolet",
        icon="mdi:lock",
        action=lambda c: c.lock_gun(),
    ),
    RheidonButtonDesc(
        key="anti_theft",
        translation_key="anti_theft",
        name="Antivol",
        icon="mdi:shield-lock",
        action=lambda c: c.anti_theft(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(RheidonButton(coordinator, d) for d in BUTTONS)


class RheidonButton(RheidonEntity, ButtonEntity):
    entity_description: RheidonButtonDesc

    def __init__(self, coordinator, description: RheidonButtonDesc) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        await self.hass.async_add_executor_job(
            self.entity_description.action, self.coordinator.client
        )
        await self.coordinator.async_request_refresh()
