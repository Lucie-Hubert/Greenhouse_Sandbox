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
    # SENSOR_AGREEMENT_PPM = 100.0 - No longer needed, as it just messes with the new averaging
    FULL_OPEN_BELOW_PPM = 800.0
    HALF_OPEN_BELOW_PPM = 900.0
    LOW_OPEN_BELOW_PPM = 1000.0

    # new constants

    K30_STUCK_TOL_PPM = 0.5
    K30_STUCK_TICKS = 3
    K30_JUMP_PPM = 200
    SCD_SNAP_PPM = 250
    OFFSET_WEIGHT = 0.1

    scd41 = readings.co2_ppm_backup
    k30 = readings.co2_ppm_primary

    if "co2_prev_k30" in state:
        k30_change = abs(k30 - state["co2_prev_k30"])
        scd41_change = abs(scd41 - state["co2_prev_scd41"])
    else:                                   
        k30_change, scd41_change = K30_STUCK_TOL_PPM, 0.0

    if k30_change < K30_STUCK_TOL_PPM:
        state["co2_k30_stuck_ticks"] = state.get("co2_k30_stuck_ticks", 0) + 1
    else:
        state["co2_k30_stuck_ticks"] = 0
    k30_bad = state["co2_k30_stuck_ticks"] >= K30_STUCK_TICKS or k30_change > K30_JUMP_PPM

    offset = state.get("co2_scd41_offset", 0.0)
    if scd41_change > SCD_SNAP_PPM:
        offset = 0.0

    if k30_bad:
        co2_value = scd41 - offset          
    else:
        co2_value = k30                     # note that a working K30 is the most accurate sensor
        if state["co2_k30_stuck_ticks"] == 0:
            offset += OFFSET_WEIGHT * ((scd41 - k30) - offset)   

    state["co2_scd41_offset"] = offset
    state["co2_prev_k30"] = k30
    state["co2_prev_scd41"] = scd41

    # no longer needed as well
    # if abs(scd41 - k30) < SENSOR_AGREEMENT_PPM:
    #     co2_value = (scd41 + k30) / 2
    # else:
    #     co2_value = scd41

    if co2_value < FULL_OPEN_BELOW_PPM:
        command = 10.0
    elif co2_value < HALF_OPEN_BELOW_PPM:
        command = 1.0
    elif co2_value < LOW_OPEN_BELOW_PPM:
        command = 0.0
    else:
        command = 0.0    

    return _clamp(command, 0, 100)
