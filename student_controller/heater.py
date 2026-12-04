"""Heater control for the GHU-2 greenhouse (percent power, 0 to 100).

Owner: Lucie Hubert
"""
from .helpers import _clamp

def control_heater(readings, setpoints, dt, state) -> float:
    """Return the heater power for this tick, a number in [0, 100].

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
        A plain dictionary you may use to remember values between ticks. To
        keep a running total, read and write it like this:
        state["heater_total"] = state.get("heater_total", 0.0) + value.
        All four actuator files share this one dictionary, so start every key
        you use with this file's name, as "heater_total" does. Two files that
        both write state["total"] overwrite each other.

    Returns
    -------
    float
        Heater power percent, from 0 to 100.
    """
    # variables
    kp = 1.2        # modifier for proportional control
    ki = 0.08        # modifier for integral control
    max = 100
    min = 0
    t_err = setpoints.temperature_c - readings.temperature_c #finds difference between current and wanted value

    #if(setpoints.is_daytime):
    #    t_err = (setpoints.temperature_c - 1.5) - readings.temperature_c
    #else:
    #    t_err = (setpoints.temperature_c + 1.5) - readings.temperature_c

    # assembly of PI controller
    p = kp * t_err      #proportional control segment
    state["heater_total"] = state.get("heater_total", 0.0) + (ki * t_err * 60)  #adds the new area to the heater integral component
    h_out = p + state.get("heater_total")

    if h_out > max:
        h_out = max
        if t_err > 0:
            state["heater_total"] = state.get("heater_total", 0.0) - (ki * t_err * 60)
    elif h_out < min:
        h_out = min
        if t_err < 0:
            state["heater_total"] = state.get("heater_total", 0.0) - (ki * t_err * 60)

    h_out = p + state.get("heater_total")
    return _clamp(h_out, min, max)
