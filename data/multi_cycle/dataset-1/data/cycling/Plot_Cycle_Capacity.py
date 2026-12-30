"""
ONE-OFF SCRIPT FOR SAMSUNG 40T MULTI-CYCLE DATASET 1

This early test used its own folder layout, cycle filenames, and column order.
This version of the capacity plot is specific to those records. For the
standard script to use with other datasets, use a recent version from the
Samsung 30Q multi-cycle repository:
https://github.com/ARTS-Laboratory/Dataset-electro-thermal-mechanical-characterization-for-Samsung-30Q/tree/main/data/multi_cycle

Place this script in data/cycling/ beside cell_1, cell_2, and cell_3.
For example, cell 1, cycle 12 is cell_1/discharge_data/1_DischargeCycle12.lvm.
The 40T files start with measurements on the first row. Their first three
columns are time (s), voltage (V), and current (A). A one-row file has no
elapsed discharge time and is omitted from the plot.
"""

#%% Import modules and set default plot formatting
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.close("all")
folder = Path(__file__).resolve().parent
images = folder / "images"
images.mkdir(exist_ok=True)


#%% Read the recorded discharge cycles
def read_cell(discharge_folder, cell_number):
    """Return discharge capacity in Ah, indexed by the cycle in the filename."""
    prefix = f"{cell_number}_DischargeCycle"
    capacities = {}
    for path in discharge_folder.glob(f"{prefix}*.lvm"):
        cycle = path.stem[len(prefix):]
        if not cycle.isdecimal() or path.stat().st_size == 0:
            continue

        time, current = np.loadtxt(path, usecols=(0, 2), ndmin=2).T
        # Discharge current is negative. Integrate adjacent samples only.
        amps = np.maximum(-current, 0.0)
        dt = np.diff(time)
        mean_amps = (amps[:-1] + amps[1:]) / 2
        # The standard plot skips clock resets and gaps longer than 10 seconds.
        valid = (dt > 0) & (dt <= 10) & np.isfinite(mean_amps)
        if valid.any():
            capacities[int(cycle)] = np.sum(mean_amps[valid] * dt[valid]) / 3600

    if not capacities:
        raise ValueError(f"No usable {prefix} files in {discharge_folder}")
    return pd.Series(capacities, dtype=float).sort_index()


cell1 = read_cell(folder / "cell_1" / "discharge_data", 1)
cell2 = read_cell(folder / "cell_2" / "discharge_data", 2)
cell3 = read_cell(folder / "cell_3" / "discharge_data", 3)

#%% Plot the figure
nominal = 4.0  # Samsung 40T nominal capacity (Ah)
plt.figure(figsize=(8, 5))
plt.axhline(nominal, color="black", linestyle="--", label="40T nominal capacity (4.0 Ah)")
plt.axhline(0.90 * nominal, color="slategray", linestyle=":", label="90% capacity (3.6 Ah)")
plt.axhline(0.80 * nominal, color="darkgoldenrod", linestyle=":", label="80% capacity (3.2 Ah)")
plt.axhline(0.70 * nominal, color="firebrick", linestyle=":", label="70% capacity (2.8 Ah)")
plt.axhline(0.60 * nominal, color="darkmagenta", linestyle=":", label="60% capacity (2.4 Ah)")
plt.axhline(0.50 * nominal, color="saddlebrown", linestyle=":", label="50% capacity (2.0 Ah)")
plt.plot(cell1.index, cell1.values, ".", markersize=3, label="Cell 1")
plt.plot(cell2.index, cell2.values, ".", markersize=3, label="Cell 2")
plt.plot(cell3.index, cell3.values, ".", markersize=3, label="Cell 3")
plt.xlim(left=0)
plt.xlabel("Recorded cycle number")
plt.ylabel("Discharge capacity (Ah)")
plt.legend(framealpha=1)
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(images / "capacity_vs_cycle.png", dpi=200)
plt.show()
