"""LED control for the GHU-2 greenhouse (percent intensity, 0 to 100).

Owner: Ayca Cavusoglu Yalcin
"""
from .helpers import _clamp

def control_leds(readings, setpoints, dt, state) -> float:
    """Return the LED intensity for this tick, a number in [0, 100].

    Parameters
    ----------
    readings : SensorReadings
        temperature_c, rh_pct, co2_ppm_primary (K30), co2_ppm_backup (SCD41),
        soil_vwc, par_umol_m2_s.
    setpoints : Setpoints
        temperature_c (day and night aware), co2_ppm, rh_pct, soil_vwc,
        is_daytime.
    dt : float
        The length of this tick in seconds (60 by default).
    state : dict
        A plain dictionary you may use to remember values between ticks.
        All four actuator files share this one dictionary, so start every
        key you use with this file's name (for example, state["leds_total"]).
        Two files that both write state["total"] overwrite each other.

    Returns
    -------
    float
        LED intensity percent, from 0 to 100.
    """
    canopy_light_setpoint = 150.0
    max_temperature_c = 28.0
    light_watt_percent = 0.9
    
    LED_error = canopy_light_setpoint - readings.par_umol_m2_s

    if(
        not setpoints.is_daytime
        or LED_error <= 0
        or readings.temperature_c > max_temperature_c
    ):
        LEDs = 0.0
    else:
        LED_err_resolve = LED_error * light_watt_percent
        LEDs = (LED_err_resolve / 300) * 100

    return float(_clamp(LEDs, 0.0, 100.0))
