import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def main():
    df = pd.read_csv("ghu2_commissioning_log.csv")

    plt.figure(1, figsize=(14,8))
    plt.axhline(y=800, color='black', linewidth=1.5, label='Setpoint')
    plt.axhline(y=1000, color='black', linewidth=1.5, label='Setpoint')
    plt.scatter(df["sol"], df["co2_reference_ppm"], color='red', label="actual ppm")
    plt.plot(df["sol"], df["co2_k30_ppm"], color='green', label="k30", lw=1, alpha=0.3)
    plt.plot(df["sol"], df["co2_scd41_ppm"],color='blue', label="scd41", lw=0.5, alpha=0.3)
    plt.xlabel("Time (sols)", fontsize=12, labelpad=10) 
    plt.ylabel("CO2 concentration (ppm)", fontsize=12, labelpad=10)
    plt.title("CO2 reading changes compared over time", fontsize=14, pad=15)
    plt.tick_params(size=11) 
    plt.tight_layout()
    plt.legend()


    plt.show()



if __name__ == "__main__":
    main()