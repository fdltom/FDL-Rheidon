"""Client (synchrone, stdlib) de l'API cloud Rheidon.

Appelé depuis HA via hass.async_add_executor_job (pas d'async ici).
Gère : login, récupération de la fiche borne (télémétrie), commandes.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.parse
import urllib.error

from .const import API_BASE, USER_AGENT, CURRENT_MIN, CURRENT_MAX

TIMEOUT = 20


class RheidonError(Exception):
    """Erreur générique de l'API Rheidon."""


class RheidonAuthError(RheidonError):
    """Identifiants refusés."""


def _ok(r) -> bool:
    if not isinstance(r, dict):
        return False
    if r.get("success") is True:
        return True
    if r.get("status") == 0:
        return True
    return r.get("code") in (0, 200, "0", "200")


def _looks_auth_error(r) -> bool:
    if not isinstance(r, dict):
        return False
    msg = (str(r.get("msg", "")) + str(r.get("message", ""))).lower()
    code = str(r.get("code", ""))
    return "token" in msg or "login" in msg or "auth" in msg or code in ("401", "403")


class RheidonClient:
    """Client minimal de l'API Rheidon (un compte, une ou plusieurs bornes)."""

    def __init__(self, email: str, password: str, dev_id: str | None = None,
                 locale: str = "fr") -> None:
        self._email = email
        self._password = password
        self.dev_id = dev_id
        self._locale = locale
        self._token: str | None = None

    # ------------------------------------------------------------------ HTTP
    def _req(self, method, path, json_body=None, query=None, _retry=True):
        url = API_BASE + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        headers = {
            "Accept-Language": self._locale,
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json, text/plain, */*",
            "User-Agent": USER_AGENT,
            "Connection": "keep-alive",
        }
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        data = json.dumps(json_body).encode("utf-8") if json_body is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            if e.code in (401, 403) and _retry:
                if self.login():
                    return self._req(method, path, json_body, query, _retry=False)
                raise RheidonAuthError("Authentification refusée")
            raise RheidonError(f"HTTP {e.code} sur {path}: {raw[:160]}")
        except Exception as e:  # noqa: BLE001
            raise RheidonError(f"Erreur réseau sur {path}: {e}") from e
        try:
            r = json.loads(raw)
        except Exception as e:  # noqa: BLE001
            raise RheidonError(f"Réponse non-JSON sur {path}: {raw[:120]}") from e
        if not _ok(r) and _retry and _looks_auth_error(r):
            if self.login():
                return self._req(method, path, json_body, query, _retry=False)
        return r

    # ----------------------------------------------------------------- login
    def login(self) -> bool:
        self._token = None
        r = self._req("POST", "/user/login", json_body={
            "loginType": "PHONE_EMAIL",
            "userName": self._email,
            "password": self._password,
        }, _retry=False)
        if not _ok(r):
            raise RheidonAuthError("Identifiants Rheidon refusés")
        data = r.get("data") or {}
        self._token = data.get("accessToken") or data.get("token")
        if not self._token:
            raise RheidonAuthError("Login OK mais aucun token renvoyé")
        return True

    # --------------------------------------------------------------- lecture
    def list_devices(self) -> list[dict]:
        r = self._req("GET", "/rt/rt-device-bind-user/list")
        rows = None
        if _ok(r):
            d = r.get("data")
            rows = d.get("list") if isinstance(d, dict) else d
        if not rows:
            r = self._req("GET", "/rt/rt-device-bind-user/page",
                          query={"pageNo": 1, "pageSize": 100})
            if _ok(r):
                d = r.get("data")
                rows = d.get("list") if isinstance(d, dict) else d
        return rows or []

    def get_device(self) -> dict | None:
        """Fiche live de la borne sélectionnée (ou la première)."""
        rows = self.list_devices()
        if not rows:
            return None
        if self.dev_id:
            for d in rows:
                if str(d.get("devId") or d.get("id")) == str(self.dev_id):
                    return d
        d = rows[0]
        if not self.dev_id:
            self.dev_id = d.get("devId") or d.get("id")
        return d

    # -------------------------------------------------------------- commandes
    def _cmd(self, path, extra=None) -> bool:
        body = {"devId": self.dev_id}
        if extra:
            body.update(extra)
        return _ok(self._req("POST", path, json_body=body))

    def start_charging(self) -> bool:
        return self._cmd("/rt/rt-device/start/charging")

    def stop_charging(self) -> bool:
        return self._cmd("/rt/rt-device/end/charging")

    def set_current(self, amps: int) -> bool:
        amps = max(CURRENT_MIN, min(CURRENT_MAX, int(amps)))
        return self._cmd("/rt/rt-device/set/charge/current", {"chargeCurrent": amps})

    def lock_gun(self) -> bool:
        return self._cmd("/rt/rt-device/lock/gun")

    def anti_theft(self) -> bool:
        return self._cmd("/rt/rt-device/lock/changeAntiTheftStatus")
