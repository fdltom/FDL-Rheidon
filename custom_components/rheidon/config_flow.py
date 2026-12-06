"""Config flow UI pour Rheidon : saisie des données + choix de la borne."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .api import RheidonAuthError, RheidonClient, RheidonError
from .const import (
    CONF_DEFAULT_CURRENT,
    CONF_DEV_ID,
    CONF_EMAIL,
    CONF_HA_URL,
    CONF_MAX_CURRENT,
    CONF_PASSWORD,
    CONF_SCAN_INTERVAL,
    CURRENT_MAX,
    CURRENT_MIN,
    DEFAULT_CURRENT,
    DEFAULT_HA_URL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)


def _device_label(d: dict) -> str:
    no = d.get("deviceNo") or "?"
    name = d.get("devName") or "Borne"
    model = d.get("deviceModel") or ""
    return f"{name} ({no}){(' — ' + model) if model else ''}"


class RheidonConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ajout de l'intégration depuis l'interface."""

    VERSION = 1

    def __init__(self) -> None:
        self._base: dict[str, Any] = {}
        self._devices: list[dict] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            client = RheidonClient(
                email=user_input[CONF_EMAIL],
                password=user_input[CONF_PASSWORD],
            )
            try:
                await self.hass.async_add_executor_job(client.login)
                devices = await self.hass.async_add_executor_job(client.list_devices)
            except RheidonAuthError:
                errors["base"] = "invalid_auth"
            except RheidonError:
                errors["base"] = "cannot_connect"
            else:
                if not devices:
                    errors["base"] = "no_device"
                else:
                    self._base = user_input
                    self._devices = devices
                    if len(devices) > 1:
                        return await self.async_step_select_device()
                    return await self._create(devices[0])

        schema = vol.Schema(
            {
                vol.Required(CONF_EMAIL): str,
                vol.Required(CONF_PASSWORD): str,
                vol.Optional(CONF_HA_URL, default=DEFAULT_HA_URL): str,
                vol.Optional(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): vol.All(vol.Coerce(int), vol.Range(min=10, max=600)),
                vol.Optional(
                    CONF_DEFAULT_CURRENT, default=DEFAULT_CURRENT
                ): vol.All(vol.Coerce(int), vol.Range(min=CURRENT_MIN, max=CURRENT_MAX)),
                vol.Optional(
                    CONF_MAX_CURRENT, default=CURRENT_MAX
                ): vol.All(vol.Coerce(int), vol.Range(min=CURRENT_MIN, max=CURRENT_MAX)),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors
        )

    async def async_step_select_device(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            chosen = next(
                (d for d in self._devices
                 if str(d.get("devId") or d.get("id")) == user_input[CONF_DEV_ID]),
                None,
            )
            if chosen is not None:
                return await self._create(chosen)

        options = {
            str(d.get("devId") or d.get("id")): _device_label(d)
            for d in self._devices
        }
        schema = vol.Schema({vol.Required(CONF_DEV_ID): vol.In(options)})
        return self.async_show_form(step_id="select_device", data_schema=schema)

    async def _create(self, device: dict) -> ConfigFlowResult:
        dev_id = str(device.get("devId") or device.get("id"))
        await self.async_set_unique_id(dev_id)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=device.get("devName") or "Borne Rheidon",
            data={
                CONF_EMAIL: self._base[CONF_EMAIL],
                CONF_PASSWORD: self._base[CONF_PASSWORD],
                CONF_DEV_ID: dev_id,
                CONF_HA_URL: self._base.get(CONF_HA_URL, DEFAULT_HA_URL),
                CONF_SCAN_INTERVAL: self._base.get(
                    CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                ),
                CONF_DEFAULT_CURRENT: self._base.get(
                    CONF_DEFAULT_CURRENT, DEFAULT_CURRENT
                ),
                CONF_MAX_CURRENT: self._base.get(CONF_MAX_CURRENT, CURRENT_MAX),
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return RheidonOptionsFlow(config_entry)


class RheidonOptionsFlow(OptionsFlow):
    """Options modifiables après coup : intervalle, ampérages, adresse HA."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self.config_entry = config_entry

    def _get(self, key, default):
        return self.config_entry.options.get(
            key, self.config_entry.data.get(key, default)
        )

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_SCAN_INTERVAL,
                    default=self._get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): vol.All(vol.Coerce(int), vol.Range(min=10, max=600)),
                vol.Optional(
                    CONF_DEFAULT_CURRENT,
                    default=self._get(CONF_DEFAULT_CURRENT, DEFAULT_CURRENT),
                ): vol.All(vol.Coerce(int), vol.Range(min=CURRENT_MIN, max=CURRENT_MAX)),
                vol.Optional(
                    CONF_MAX_CURRENT,
                    default=self._get(CONF_MAX_CURRENT, CURRENT_MAX),
                ): vol.All(vol.Coerce(int), vol.Range(min=CURRENT_MIN, max=CURRENT_MAX)),
                vol.Optional(
                    CONF_HA_URL,
                    default=self._get(CONF_HA_URL, DEFAULT_HA_URL),
                ): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
