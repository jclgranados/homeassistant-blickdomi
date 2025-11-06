"""Config flow para la integración BlickDomi Smart Blinds."""

import logging
import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult

from .const import (
    DOMAIN,
    CONF_CLIENT_ID,
    CONF_CLIENT_SECRET,
    CONF_CODE,
    CONF_ACCESS_TOKEN,
    CONF_TOKEN_URL,
    CONF_BUILDINGS_URL,
)

_LOGGER = logging.getLogger(__name__)


class BlickDomiConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow para la integración BlickDomi."""

    VERSION = 1
    CONNECTION_CLASS = config_entries.CONN_CLASS_CLOUD_POLL

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Primer paso del config flow: solicitar credenciales al usuario."""

        errors = {}

        if user_input is not None:
            client_id = user_input.get(CONF_CLIENT_ID)
            client_secret = user_input.get(CONF_CLIENT_SECRET)
            code = user_input.get(CONF_CODE)

            try:
                # Intentamos obtener el access_token
                token = await self._get_access_token(client_id, client_secret, code)
                # Validamos el token llamando al endpoint de edificios
                await self._validate_token(token)
            except Exception as e:
                _LOGGER.error("Error validando credenciales BlickDomi: %s", e)
                errors["base"] = "auth"
            else:
                # Creamos la entrada de configuración
                return self.async_create_entry(
                    title="BlickDomi Smart Blinds",
                    data={
                        CONF_CLIENT_ID: client_id,
                        CONF_CLIENT_SECRET: client_secret,
                        CONF_CODE: code,
                        CONF_ACCESS_TOKEN: token,
                    },
                )

        # Formulario para pedir credenciales usando voluptuous.Schema
        data_schema = vol.Schema(
            {
                vol.Required(CONF_CLIENT_ID): str,
                vol.Required(CONF_CLIENT_SECRET): str,
                vol.Required(CONF_CODE): str,
            }
        )

        return self.async_show_form(step_id="user", data_schema=data_schema, errors=errors)

    async def _get_access_token(self, client_id: str, client_secret: str, code: str) -> str:
        """Obtiene el access_token del servidor BlickDomi mediante OAuth2."""

        payload = {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "Authorization_Code",
            "code": code,
        }

        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        async with aiohttp.ClientSession() as session:
            async with session.post(CONF_TOKEN_URL, data=payload, headers=headers) as resp:
                if resp.status != 200:
                    raise Exception(f"Error obteniendo token: HTTP {resp.status}")
                resp_json = await resp.json()
                access_token = resp_json.get("Remote_Data", {}).get("Access_Token")
                if not access_token:
                    raise Exception("No se recibió access_token")
                return access_token

    async def _validate_token(self, token: str) -> None:
        """Valida el access_token haciendo una llamada de prueba a /users/buildings."""

        headers = {"Authorization": f"Bearer {token}"}

        async with aiohttp.ClientSession() as session:
            async with session.get(CONF_BUILDINGS_URL, headers=headers) as resp:
                if resp.status != 200:
                    raise Exception(f"Token inválido o expirado: HTTP {resp.status}")


