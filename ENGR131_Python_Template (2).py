import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def main():
    df = pd.read_csv("mission_log.csv")

    

    plt.figure(1, figsize=(14,8))
    plt.axhline(y=18, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=23, color='black', linewidth=1.5)
    plt.plot(df["sol"], df["t_in_c"], alpha=0.5, lw=0.5)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Greenhouse Temp (C)", fontsize=12, labelpad=10)
    plt.title("Sol vs. Greenhouse Temp", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.grid(axis="y")
    plt.axhspan(16, 20, color ='green', alpha = 0.1, label='Nominal Range')
    plt.axhspan(21, 25, color='green', alpha=0.1)
    plt.fill_between(df["sol"], 12, 30, where=df["dust_storm_active"], color='yellow', alpha = 0.3, label='dust storm')
    plt.legend()

    plt.figure(2, figsize=(14,8))
    plt.axhline(y=800, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=1000, color='black', linewidth=1.5, label='Setpoint')
    plt.plot(df["sol"], df["co2_ppm"], color='red', label="actual ppm")
    plt.plot(df["sol"], df["co2_k30_reading"], color='green', label="k30", lw=0.5, alpha=0.3)
    plt.plot(df["sol"], df["co2_scd41_reading"],color='blue', label="scd41", lw=0.5, alpha=0.3)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("CO2 concentration (ppm)", fontsize=12, labelpad=10)
    plt.title("CO2 reading changes compared over time", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.legend()

    plt.figure(3, figsize=(14,8))
    plt.plot(df["sol"],df["led_pct"], label="led")
    plt.plot(df["sol"],df["heater_pct"], color='red', label="heater", lw=0.5, alpha=0.5)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("Actuator control (%)", fontsize=12, labelpad=10)
    plt.title("Heater and LED activation percent over time", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.fill_between(df["sol"], 0, 100, where=df["dust_storm_active"], color='yellow', alpha = 0.3, label='dust storm')
    plt.legend()

    plt.figure(4, figsize=(14,8))
    plt.plot(df["sol"],df["rh_pct"])
    plt.title("Relative humidity over time", fontsize=14, pad=15)
    plt.axhspan(40, 60, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(5, figsize=(14,8))
    plt.plot(df["sol"],df["soil_vwc"])
    plt.title("VWC over time", fontsize=14, pad=15)
    plt.axhspan(0.1, 0.7, color ='green', alpha = 0.1, label='Nominal Range')

    plt.figure(6, figsize=(14,8))
    plt.plot(df["sol"],df["par_umol"])
    plt.title("light over time", fontsize=14, pad=15)
    plt.axhline(y=150, color='black', linewidth=1.5)

    
    plt.show()


if __name__ == "__main__":
    main()
