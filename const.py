"""Constantes oficiales para la integración BlickDomi."""

DOMAIN = "blickdomi"
NAME = "BlickDomi Smart Blinds"
MANUFACTURER = "BlickDomi"

# Parámetros de configuración OAuth2
CONF_CLIENT_ID = "client_id"
CONF_CLIENT_SECRET = "client_secret"
CONF_CODE = "code"
CONF_ACCESS_TOKEN = "access_token"

# URLs confirmadas
CONF_TOKEN_URL = "https://www.mysmartwindow.com:22222/hope/v3/oauth2/access_token"
CONF_BUILDINGS_URL = "https://www.mysmartwindow.com:22222/hope/v3/users/buildings"

# Plataforma base
PLATFORM = "cover"
SCAN_INTERVAL = 60  # segundos entre actualizaciones (si se usa polling)

# Atributos de dispositivo
ATTR_ROOM = "room"
ATTR_IP = "ip"
ATTR_WINDOW_ID = "window_id"
ATTR_DESCRIPTION = "description"
ATTR_LAST_CONNECTION = "last_connection"
ATTR_SERVICES = "services"

PLATFORMS = ["cover"]
