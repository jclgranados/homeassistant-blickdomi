import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN


class BlickDomiOptionsFlowHandler(config_entries.OptionsFlow):
    """Gestión de opciones para calibración por tiempo."""

    def __init__(self, config_entry: config_entries.ConfigEntry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Pantalla inicial de opciones."""
        if user_input is not None:
            return self.async_create_entry(title="Configuración guardada", data=user_input)

        # Obtener lista de persianas detectadas
        hass_data = self.hass.data.get(DOMAIN, {})
        buildings = hass_data.get("buildings", [])
        calibration_schema = {}

        for building in buildings:
            rooms = building.get("Building", {}).get("Rooms", [])
            for room in rooms:
                windows = room.get("Room", {}).get("Windows")
                if not windows:
                    continue
                for w in windows:
                    window = w.get("Window")
                    if not window:
                        continue
                    window_id = window.get("Id_Window")
                    name = window.get("Name", window_id)
                    default_value = self.config_entry.options.get(window_id, 10.0)
                    calibration_schema[vol.Required(window_id, default=default_value)] = vol.Coerce(float)

        if not calibration_schema:
            calibration_schema[vol.Required("sin_persianas", default=0)] = vol.Coerce(float)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(calibration_schema),
            description_placeholders={"note": "Introduce el tiempo total de apertura (segundos) para cada persiana."},
        )

