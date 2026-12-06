"""Constantes de l'intégration Rheidon."""
from __future__ import annotations

DOMAIN = "rheidon"

CONF_EMAIL = "email"
CONF_PASSWORD = "password"
CONF_DEV_ID = "dev_id"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_HA_URL = "ha_url"
CONF_DEFAULT_CURRENT = "default_current"
CONF_MAX_CURRENT = "max_current"

DEFAULT_SCAN_INTERVAL = 30  # secondes
CURRENT_MIN = 6
CURRENT_MAX = 32
DEFAULT_CURRENT = 16
DEFAULT_HA_URL = "http://192.168.1.200:8123"

API_BASE = "https://api.rheidon-tech.com/app-api"

# L'API coupe la connexion si le User-Agent n'imite pas l'app uni-app iOS.
USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Html5Plus/1.0 "
    "(Immersed/47) uni-app"
)

# Mapping du champ 'status' remonté par la borne -> libellé lisible.
STATUS_LABELS = {
    0: "Hors ligne",
    1: "Disponible",
    2: "En charge",
    3: "Terminé",
    4: "Défaut",
    5: "En attente",
}
