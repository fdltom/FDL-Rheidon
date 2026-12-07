"""Entité de base partagée : rattache tout au même appareil HA."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import RheidonCoordinator


class RheidonEntity(CoordinatorEntity[RheidonCoordinator]):
    """Base : expose device_info et l'accès à la fiche borne."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: RheidonCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_unique_id = f"{coordinator.dev_id}_{key}"

    @property
    def device(self) -> dict:
        return self.coordinator.data or {}

    @property
    def device_info(self) -> DeviceInfo:
        d = self.coordinator.data or {}
        info = DeviceInfo(
            identifiers={(DOMAIN, str(self.coordinator.dev_id))},
            name=d.get("devName") or "Borne Rheidon",
            manufacturer="Rheidon",
            model=d.get("deviceModel") or "Wallbox",
            serial_number=d.get("deviceNo"),
        )
        ha_url = getattr(self.coordinator, "ha_url", None)
        if ha_url:
            info["configuration_url"] = ha_url
        return info
