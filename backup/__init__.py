"""Inicialización de la integración BlickDomi."""

import logging
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PLATFORM, CONF_CLIENT_ID, CONF_CLIENT_SECRET, CONF_CODE, CONF_ACCESS_TOKEN

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [PLATFORM]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Configura BlickDomi a partir de una entrada de configuración."""

    _LOGGER.debug("Configurando integración BlickDomi con entrada: %s", entry.as_dict())

    # Guardamos los datos de la entrada en hass.data
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        CONF_CLIENT_ID: entry.data.get(CONF_CLIENT_ID),
        CONF_CLIENT_SECRET: entry.data.get(CONF_CLIENT_SECRET),
        CONF_CODE: entry.data.get(CONF_CODE),
        CONF_ACCESS_TOKEN: entry.data.get(CONF_ACCESS_TOKEN),
    }

    # Configura las plataformas asociadas (cover)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _LOGGER.info("Integración BlickDomi configurada correctamente")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Desinstala la integración BlickDomi."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    _LOGGER.info("Integración BlickDomi desinstalada correctamente")
    return unload_ok

