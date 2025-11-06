"""Plataforma de persianas inteligentes para BlickDomi."""

import logging
import aiohttp
import asyncio
import json
from homeassistant.components.cover import CoverEntity, CoverEntityFeature
from homeassistant.const import STATE_OPEN, STATE_CLOSED
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry

from .const import DOMAIN, CONF_ACCESS_TOKEN, CONF_BUILDINGS_URL

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Configura las entidades de cover desde la entrada de configuración."""

    data = hass.data[DOMAIN][entry.entry_id]
    token = data.get(CONF_ACCESS_TOKEN)

    if not token:
        _LOGGER.error("No se encontró access_token en la configuración.")
        return

    headers = {"Authorization": f"Bearer {token}"}

    # Llamada a la API para obtener todas las persianas
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(CONF_BUILDINGS_URL, headers=headers) as response:
                if response.status != 200:
                    _LOGGER.error("Error obteniendo persianas: %s", response.status)
                    return
                resp_json = await response.json()
        except Exception as e:
            _LOGGER.error("Error solicitando persianas: %s", e)
            return

    entities = []

    # Procesar todas las habitaciones y ventanas activas
    creator_buildings = resp_json.get("Remote_Data", {}).get("Creator_Buildings", [])
    for building in creator_buildings:
        rooms = building.get("Home", {}).get("Rooms", [])
        for room in rooms:
            windows = room.get("Room", {}).get("Windows")
            if not windows:
                continue  # saltamos habitaciones sin persianas
            for w in windows:
                window = w.get("Window")
                if window and window.get("Active") == 1:
                    entities.append(BlickDomiCover(window))

    async_add_entities(entities, True)
    _LOGGER.info("Creadas %d persianas BlickDomi", len(entities))


class BlickDomiCover(CoverEntity):
    """Representación de una persiana inteligente BlickDomi."""

    def __init__(self, window):
        self._window = window
        self._attr_name = window.get("Name", "Persiana sin nombre")
        self._device_id = window.get("Id_Window")
        self._ip = window.get("Ip")
        self._state = STATE_CLOSED
        self._services = window.get("Services", [])

    # ---------- Propiedades obligatorias ----------
    @property
    def unique_id(self):
        """ID único para cada entidad."""
        return f"blickdomi_{self._device_id}"

    @property
    def name(self):
        """Nombre de la entidad."""
        return self._attr_name

    @property
    def supported_features(self):
        """Indica las funciones soportadas por la persiana."""
        return (
            CoverEntityFeature.OPEN
            | CoverEntityFeature.CLOSE
            | CoverEntityFeature.STOP
        )

    @property
    def is_closed(self):
        """Devuelve True si la persiana está cerrada."""
        return self._state == STATE_CLOSED

    # ---------- Device Info (agrupación en Integraciones) ----------
    @property
    def device_info(self):
        """Información del dispositivo para Home Assistant."""
        return {
            "identifiers": {(DOMAIN, self._device_id)},
            "name": self._attr_name,
            "manufacturer": "BlickDomi",
            "model": "Smart Window",
            "sw_version": "1.0",
        }

    # ---------- Comandos ----------
    async def async_open_cover(self, **kwargs):
        """Sube la persiana."""
        await self._send_command(7)
        self._state = STATE_OPEN
        self.async_write_ha_state()

    async def async_close_cover(self, **kwargs):
        """Baja la persiana."""
        await self._send_command(8)
        self._state = STATE_CLOSED
        self.async_write_ha_state()

    async def async_stop_cover(self, **kwargs):
        """Detiene la persiana."""
        await self._send_command(9)

    async def _send_command(self, op_code: int):
        """Envía un comando TCP a la persiana."""
        if not self._ip:
            _LOGGER.error("No hay IP configurada para la persiana %s", self._attr_name)
            return

        try:
            reader, writer = await asyncio.open_connection(self._ip, 9500)
            payload = json.dumps({"Op": op_code}).encode()
            writer.write(payload)
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            _LOGGER.debug(
                "Comando %d enviado correctamente a la persiana %s (%s)",
                op_code,
                self._attr_name,
                self._ip,
            )
        except Exception as e:
            _LOGGER.error(
                "Error enviando comando %d a la persiana %s (%s): %s",
                op_code,
                self._attr_name,
                self._ip,
                e,
            )

