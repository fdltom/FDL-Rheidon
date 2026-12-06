"""Intégration Rheidon+ (borne de recharge) pour Home Assistant."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .api import RheidonClient
from .const import (
    CONF_DEFAULT_CURRENT,
    CONF_DEV_ID,
    CONF_EMAIL,
    CONF_HA_URL,
    CONF_MAX_CURRENT,
    CONF_PASSWORD,
    CONF_SCAN_INTERVAL,
    CURRENT_MAX,
    DEFAULT_CURRENT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .coordinator import RheidonCoordinator


def _opt(entry, key, default):
    """Valeur d'option si définie, sinon valeur de setup, sinon défaut."""
    return entry.options.get(key, entry.data.get(key, default))

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BUTTON,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Mettre en place l'intégration depuis une entrée de configuration."""
    client = RheidonClient(
        email=entry.data[CONF_EMAIL],
        password=entry.data[CONF_PASSWORD],
        dev_id=entry.data.get(CONF_DEV_ID),
    )
    # Login dans l'executor (bloquant).
    await hass.async_add_executor_job(client.login)

    coordinator = RheidonCoordinator(
        hass,
        client,
        scan_interval=_opt(entry, CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        default_current=_opt(entry, CONF_DEFAULT_CURRENT, DEFAULT_CURRENT),
        max_current=_opt(entry, CONF_MAX_CURRENT, CURRENT_MAX),
        ha_url=_opt(entry, CONF_HA_URL, None),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Décharger l'intégration."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Recharger quand les options changent (ex. intervalle de poll)."""
    await hass.config_entries.async_reload(entry.entry_id)
