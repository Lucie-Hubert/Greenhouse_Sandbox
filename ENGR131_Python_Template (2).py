import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import math
from martian_greenhouse_sim.constants import SOL_SECONDS

setpoint_day = 25
setpoint_night = 18

def setpoint_c(time_s):
    day = math.sin(2 * math.pi * time_s / SOL_SECONDS - math.pi / 2) > 0
    if (day):
        return setpoint_day
    else:
        return setpoint_night

def summarize_sol(rows):
    setpoint = rows["time_s"].apply(setpoint_c )

    temp_err = (rows["t_in_c"] - setpoint).abs()
    mean_temp_err = temp_err.mean()
    pct_temp_in_band = (temp_err.between(setpoint - 2, setpoint + 2).sum() / len(rows)) * 100
    pct_co2_in_band = (rows["co2_ppm"].between(800, 1000).sum()/ len(rows)) * 100
    # Calculate interval lengths.
    intervals = 60
    # Calculate energy in kWh.
    energy_kwh = (
        rows["electrical_w"] * intervals
    ).sum() / 3_600_000
    storm = rows["dust_storm_active"].astype(bool).any()
    k30_frozen_min = (rows["co2_freeze_active"].astype(bool) * intervals).sum() / 60
    scd41_drift_min = (rows["scd41_drift_active"].astype(bool) * intervals).sum() / 60
    
    return {
        "mean_temp_error_c": mean_temp_err,
        "pct_temp_in_band": pct_temp_in_band,
        "pct_co2_in_band": pct_co2_in_band,
        "storm": storm,
        "k30_frozen_min": k30_frozen_min,
        "scd41_drift_min": scd41_drift_min,
    }



def main():
    missions = {
        1: "mission_log_42.csv",
        2: "mission_log_32.csv",
        3: "mission_log_22.csv"
    }

    results = []

    for seed, filename in missions.items():

        df = pd.read_csv(filename)

        df["sol"] = (df["time_s"] // SOL_SECONDS).astype(int)

        for sol, rows in df.groupby("sol"):

            sol_start = sol * SOL_SECONDS
            sol_end = (sol + 1) * SOL_SECONDS

            # Skip incomplete sols.
            if rows["time_s"].min() > sol_start:
                continue

            if rows["time_s"].max() < sol_end - 60:
                continue

            # Calculate metrics for this sol.
            metrics = summarize_sol(rows)

            # Add mission and sol identifiers.
            metrics["seed"] = seed
            metrics["sol"] = sol

            results.append(metrics)

    # Create dataframe AFTER both loops finish.
    results_df = pd.DataFrame(results)

    # Arrange columns in the requested order.
    results_df = results_df.reindex(columns=[
        "seed",
        "sol",
        "mean_temp_error_c",
        "pct_temp_in_band",
        "pct_co2_in_band",
        "energy_kwh",
        "storm",
        "k30_frozen_min",
        "scd41_drift_min"
    ])

    # Save results.
    results_df.to_csv("per_sol_metrics.csv", index=False)


    plt.figure(1, figsize=(14,8))
    plt.axhline(y=18, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=23, color='black', linewidth=1.5)
    plt.plot(df_42["sol"], df_42["t_in_c"], alpha=0.3, lw=0.5, color='red')
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Greenhouse Temp (C)", fontsize=12, labelpad=10)
    plt.title("Sol vs. Greenhouse Temp", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.grid(axis="y")
    plt.axhspan(16, 20, color ='green', alpha = 0.1, label='Nominal Range')
    plt.axhspan(21, 25, color='green', alpha=0.1)
    plt.fill_between(df_42["sol"], 12, 30, where=df_42["dust_storm_active"], color='yellow', alpha = 0.3, label='dust storm')
    plt.legend()

    plt.figure(2, figsize=(14,8))
    plt.axhline(y=800, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=1000, color='black', linewidth=1.5, label='Setpoint')
    plt.plot(df_42["sol"], df_42["co2_ppm"], color='red', label="actual ppm")
    plt.plot(df_42["sol"], df_42["co2_k30_reading"], color='green', label="k30", lw=0.5, alpha=0.3)
    plt.plot(df_42["sol"], df_42["co2_scd41_reading"],color='blue', label="scd41", lw=0.5, alpha=0.3)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("CO2 concentration (ppm)", fontsize=12, labelpad=10)
    plt.title("CO2 reading changes compared over time", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.legend()

    plt.figure(3, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["led_pct"], label="led")
    plt.plot(df_42["sol"],df_42["heater_pct"], color='red', label="heater", lw=0.5, alpha=0.5)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Actuator control (%)", fontsize=12, labelpad=10)
    plt.title("Heater and LED activation percent over time", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.fill_between(df_42["sol"], 0, 100, where=df_42["dust_storm_active"], color='yellow', alpha = 0.3, label='dust storm')
    plt.legend()

    plt.figure(4, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["rh_pct"])
    plt.title("Relative humidity over time", fontsize=14, pad=15)
    plt.axhspan(40, 60, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(5, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["soil_vwc"])
    plt.title("VWC over time", fontsize=14, pad=15)
    plt.axhspan(0.1, 0.7, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(6, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["par_umol"])
    plt.title("light over time", fontsize=14, pad=15)
    plt.axhline(y=150, color='black', linewidth=1.5)

    
    #plt.show()


if __name__ == "__main__":
    main()
