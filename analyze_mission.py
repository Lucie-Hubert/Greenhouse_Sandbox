import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import math
from martian_greenhouse_sim.constants import SOL_SECONDS
from pathlib import Path

setpoint_day = 25
setpoint_night = 18

def setpoint_c(time_s):
    day = math.sin(2 * math.pi * time_s / SOL_SECONDS - math.pi / 2) > 0
    if (day):
        return setpoint_day
    else:
        return setpoint_night

def find_windows(flags, times):
    windows = []
    start = None

    flags = list(flags)
    times = list(times)

    for i, active in enumerate(flags):
        if active and start is None:
            start = times[i]

        elif not active and start is not None:
            windows.append((start, times[i]))
            start = None

    if start is not None:
        windows.append((start, times[-1] + 60))

    return windows


def summarize_sol(rows):
    setpoint = rows["time_s"].apply(setpoint_c)

    temp_err = (rows["t_in_c"] - setpoint).abs()
    mean_temp_err = temp_err.mean()
    pct_temp_in_band = (temp_err.between(-2, 2).sum() / len(rows)) * 100

    pct_co2_in_band = (rows["co2_ppm"].between(800, 1000).sum()/ len(rows)) * 100

    energy_kwh = (rows["electrical_w"] * 60).sum() / 3_600_000

    storm_windows = find_windows(rows["dust_storm_active"], rows["time_s"])
    storm_min = 0
    for start, end in storm_windows:
        storm_min += end - start
    storm_min = storm_min / 60

    k30_windows = find_windows(rows["co2_freeze_active"], rows["time_s"])

    k30_frozen_min = 0
    for start, end in k30_windows:
        k30_frozen_min += end - start

    k30_frozen_min = k30_frozen_min / 60

    scd41_windows = find_windows(rows["scd41_drift_active"], rows["time_s"])

    scd41_drift_min = 0
    for start, end in scd41_windows:
        scd41_drift_min += end - start

    scd41_drift_min = scd41_drift_min / 60
    
    return {
        "mean_temp_error_c": mean_temp_err,
        "pct_temp_in_band": pct_temp_in_band,
        "pct_co2_in_band": pct_co2_in_band,
        "energy_kwh": energy_kwh,
        "storm": storm_min,
        "k30_frozen_min": k30_frozen_min,
        "scd41_drift_min": scd41_drift_min,
    }



def main():
    folder = Path(__file__).parent

    missions = {
        42: folder / "mission_log_42.csv",
        32: folder / "mission_log_32.csv",
        22: folder / "mission_log_22.csv"
    }

    results = []

    for seed, filename in missions.items():

        df = pd.read_csv(filename)

        df["sol"] = (df["time_s"] // SOL_SECONDS).astype(int)

        for sol, rows in df.groupby("sol"):

            sol_start = sol * SOL_SECONDS
            sol_end = (sol + 1) * SOL_SECONDS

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

    df_42 = pd.read_csv("mission_log_42.csv")

    plt.figure(1, figsize=(14,8))
    plt.axhline(y=18, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=23, color='black', linewidth=1.5)
    plt.plot(df_42["sol"], df_42["t_in_c"], alpha=0.3, lw=0.5, color='red', label='greenhouse temp')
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
    plt.axhspan(800, 1000, color ='green', alpha = 0.1, label='Nominal Range')
    plt.plot(df_42["sol"], df_42["co2_ppm"], color='red', label="actual ppm")
    plt.plot(df_42["sol"], df_42["co2_k30_reading"], color='green', label="k30", lw=0.5, alpha=0.3)
    plt.plot(df_42["sol"], df_42["co2_scd41_reading"],color='blue', label="scd41", lw=0.5, alpha=0.3)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("CO2 concentration (ppm)", fontsize=12, labelpad=10)
    plt.title("CO2 reading changes compared over time", fontsize=14, pad=15)
    plt.fill_between(df_42["sol"], 300, 1450, where=df_42["co2_freeze_active"], color='yellow', alpha = 0.3, label='freeze')
    plt.fill_between(df_42["sol"], 300, 1450, where=df_42["scd41_drift_active"], color='orange', alpha = 0.3, label='drift')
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
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Relative Humidity (%)", fontsize=12, labelpad=10)
    plt.tight_layout()
    plt.axhspan(40, 60, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(5, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["soil_vwc"])
    plt.title("VWC over time", fontsize=14, pad=15)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("VWC (cm^3/cm^3)", fontsize=12, labelpad=10)
    plt.tight_layout()
    plt.axhspan(0.1, 0.7, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(6, figsize=(14,8))
    plt.plot(df_42["sol"],df_42["par_umol"])
    plt.title("light over time", fontsize=14, pad=15)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Canopy light (umol/m^2/s)", fontsize=12, labelpad=10)
    plt.tight_layout()
    plt.axhline(y=150, color='black', linewidth=1.5)

    results_df_42 = results_df[results_df['seed'] == 42]
    results_df_32 = results_df[results_df['seed'] == 32]
    results_df_22 = results_df[results_df['seed'] == 22]

    plt.figure(7, figsize=(10,6))
    plt.plot(results_df_42["sol"],results_df_42["pct_co2_in_band"],color='red',label='seed 42')
    plt.plot(results_df_32["sol"],results_df_32["pct_co2_in_band"],color='blue',label='seed 32')
    plt.plot(results_df_22["sol"],results_df_22["pct_co2_in_band"],color='green',label='seed 22')
    plt.ylim(0,100)
    plt.title("daily co2 correctness percent across trials", fontsize=14, pad=15)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("percent within range", fontsize=12, labelpad=10)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.legend()

    plt.figure(8, figsize=(10,6))
    plt.plot(results_df_42["sol"],results_df_42["pct_temp_in_band"],color='red',label='seed 42')
    plt.plot(results_df_32["sol"],results_df_32["pct_temp_in_band"],color='blue',label='seed 32')
    plt.plot(results_df_22["sol"],results_df_22["pct_temp_in_band"],color='green',label='seed 22')
    plt.ylim(0,100)
    plt.title("daily temp correctness percent across trials", fontsize=14, pad=15)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("percent within range", fontsize=12, labelpad=10)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.legend()    
    
    plt.show()

    print("\n========== MISSION SCOREBOARD ==========")

    launch_masses = []
    temp_errors = []
    co2_percentages = []
    sols_counts = []
    energy_wh = []

    for seed, filename in missions.items():

        mission_results = results_df[results_df["seed"] == seed]

        # Calculate average temperature error.
        mean_temp_error = mission_results["mean_temp_error_c"].mean()

        # Calculate average CO2 percentage.
        pct_co2 = mission_results["pct_co2_in_band"].mean()

        # Count sols survived using the original mission dataframe.
        mission_df = pd.read_csv(filename)
        sols_survived = (mission_df["time_s"] // SOL_SECONDS).nunique()

        # Calculate battery and launch mass.
        energy_worst_sol = mission_results["energy_kwh"].max() * 1000

        battery_mass = energy_worst_sol / (0.80 * 125)

        launch_mass = battery_mass + 160.2

        # Store values for worst mission calculations.
        temp_errors.append(mean_temp_error)
        co2_percentages.append(pct_co2)
        sols_counts.append(sols_survived)
        launch_masses.append(launch_mass)
        energy_wh.append(energy_worst_sol)

        # Print individual mission results.
        print(f"\nMission {seed}")
        print(f"Mean temperature error: {mean_temp_error:.2f} C")
        print(f"CO2 in band: {pct_co2:.2f}%")
        print(f"enegry consumed: {energy_worst_sol:.2f} wh")
        print(f"Sols survived: {sols_survived}")
        print(f"Launch mass: {launch_mass:.2f} kg")

    # Print worst results across all missions.
    print("\n========== WORST MISSION RESULTS ==========")

    print(f"Worst temperature error: {max(temp_errors):.2f} C")
    print(f"Worst CO2 in band: {min(co2_percentages):.2f}%")
    print(f"Worst energy consumption: {max(energy_wh):.2f} wh")
    print(f"Fewest sols survived: {min(sols_counts)}")
    print(f"Highest launch mass: {max(launch_masses):.2f} kg")


if __name__ == "__main__":
    main()
