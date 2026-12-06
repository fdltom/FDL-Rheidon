"""DataUpdateCoordinator : interroge périodiquement la borne."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RheidonClient, RheidonError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class RheidonCoordinator(DataUpdateCoordinator):
    """Récupère la fiche live de la borne et la partage aux entités."""

    def __init__(self, hass: HomeAssistant, client: RheidonClient,
                 scan_interval: int, default_current: int, max_current: int,
                 ha_url: str | None = None) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client
        self.default_current = default_current
        self.max_current = max_current
        self.ha_url = ha_url

    async def _async_update_data(self) -> dict:
        try:
            data = await self.hass.async_add_executor_job(self.client.get_device)
        except RheidonError as err:
            raise UpdateFailed(f"Erreur API Rheidon : {err}") from err
        if not data:
            raise UpdateFailed("Aucune borne renvoyée par l'API Rheidon")
        return data

    @property
    def dev_id(self) -> str | None:
        return self.client.dev_id
