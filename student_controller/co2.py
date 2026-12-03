"""CO2 valve control for the GHU-2 greenhouse (percent open, 0 to 100).

Owner: Landon Turk
"""
from .helpers import _clamp

def control_co2(readings, setpoints, dt, state) -> float:
    """Return the CO2 valve opening for this tick, a number in [0, 100].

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
        key you use with this file's name (for example, state["co2_total"]).
        Two files that both write state["total"] overwrite each other.

    Returns
    -------
    float
        CO2 valve opening percent, from 0 to 100.
    """
    SENSOR_AGREEMENT_PPM = 100.0
    FULL_OPEN_BELOW_PPM = 820.0
    HALF_OPEN_BELOW_PPM = 900.0
    LOW_OPEN_BELOW_PPM = 1000.0
    scd41 = readings.co2_ppm_backup
    k30 = readings.co2_ppm_primary

    if abs(scd41 - k30) < SENSOR_AGREEMENT_PPM:
        co2_value = (scd41 + k30) / 2
    else:
        co2_value = scd41

    if co2_value < FULL_OPEN_BELOW_PPM:
        command = 10.0
    elif co2_value < HALF_OPEN_BELOW_PPM:
        command = 0.2
    elif co2_value < LOW_OPEN_BELOW_PPM:
        command = 0.0
    else:
        command = 0.0    

    return _clamp(command, 0, 100)
