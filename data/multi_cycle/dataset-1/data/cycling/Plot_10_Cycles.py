"""
ONE-OFF SCRIPT FOR SAMSUNG 40T MULTI-CYCLE DATASET 1

This early test has its own folder layout, filenames, and measurement order.
Use this script for this 40T dataset only. For other tests, use the standard
Plot_10_Cycles.py from a recent version of the Samsung 30Q multi-cycle dataset:
https://github.com/ARTS-Laboratory/Dataset-electro-thermal-mechanical-characterization-for-Samsung-30Q/tree/main/data/multi_cycle

Place this script in data/cycling/ beside cell_1, cell_2, and cell_3.
For example, the two records for cell 1, cycle 12 are:
    cell_1/charging_data/1_ChargeCycle12.lvm
    cell_1/discharge_data/1_DischargeCycle12.lvm

Each file starts its own clock at zero. Pair the files by their recorded
cycle number. For display, place discharge immediately after charge on the
time axis. This shows both phase durations and omits any wait between them.
The five headerless columns are time, voltage, current, temperature, and
strain. Flat temperature and strain readings are shown as recorded.
"""

#%% Import modules and set up the output folder
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.close("all")
folder = Path(__file__).resolve().parent
images = folder / "images"
images.mkdir(exist_ok=True)


#%% Find charge and discharge files with the same recorded cycle number
def has_trace(path):
    """A one-row record has no elapsed time to plot."""
    if not path.is_file():
        return False
    with path.open() as rows:
        first = rows.readline().split()
        if not first:
            return False
        start = float(first[0])
        return any(float(row.split()[0]) > start for row in rows if row.strip())


def paired_cycles(cell, number):
    pairs = {}
    prefix = f"{number}_DischargeCycle"
    for discharge in (cell / "discharge_data").glob(f"{prefix}*.lvm"):
        suffix = discharge.stem[len(prefix):]
        if not suffix.isdecimal():
            continue
        charge = cell / "charging_data" / f"{number}_ChargeCycle{suffix}.lvm"
        if has_trace(discharge) and has_trace(charge):
            pairs[int(suffix)] = (charge, discharge)
    return pairs


cell1 = paired_cycles(folder / "cell_1", 1)
cell2 = paired_cycles(folder / "cell_2", 2)
cell3 = paired_cycles(folder / "cell_3", 3)
shared = sorted(cell1.keys() & cell2.keys() & cell3.keys())
counts = [len(cell1), len(cell2), len(cell3)]
print(f"Paired cycles per cell: {counts}. Shared cycles: {len(shared)}.")
if not shared:
    raise ValueError("No shared cycles with charge and discharge traces. Check the cell folders.")

# Take the last usable cycle in each tenth (10, 20, ..., 100 for 100 cycles).
n = min(10, len(shared))
indices = np.ceil(np.arange(1, n + 1) * len(shared) / n).astype(int) - 1
selected = [shared[index] for index in indices]

#%% Plot one figure per selected cycle, with one panel for each cell
for figure_number, cycle in enumerate(selected, start=1):
    fig, axes = plt.subplots(3, 1, figsize=(12, 9))
    fig.subplots_adjust(left=.16, right=.84, top=.88, bottom=.08, hspace=.60)

    for number, (ax, cell) in enumerate(zip(axes, (cell1, cell2, cell3)), start=1):
        charge, discharge = cell[cycle]
        tc, vc, ic, temp_c, strain_c = np.loadtxt(charge).T
        td, vd, idis, temp_d, strain_d = np.loadtxt(discharge).T
        tc = tc - tc[0]
        td = td - td[0] + tc[-1]

        voltage_ax = ax.twinx()
        voltage_ax.spines["right"].set_visible(False)
        voltage_ax.spines["left"].set_position(("outward", 56))
        voltage_ax.yaxis.set_label_position("left")
        voltage_ax.yaxis.tick_left()
        temp_ax = ax.twinx()
        strain_ax = ax.twinx()
        strain_ax.spines["right"].set_position(("outward", 64))

        ax.plot(tc, ic, color="tab:blue", label="Charge current")
        ax.plot(td, idis, "--", color="tab:blue", label="Discharge current")
        voltage_ax.plot(tc, vc, color="tab:purple", label="Charge voltage")
        voltage_ax.plot(td, vd, "--", color="tab:purple", label="Discharge voltage")
        temp_ax.plot(tc, temp_c, color="tab:orange", label="Charge temperature")
        temp_ax.plot(td, temp_d, "--", color="tab:orange", label="Discharge temperature")
        strain_ax.plot(tc, strain_c * 1e6, color="tab:green", label="Charge strain")
        strain_ax.plot(td, strain_d * 1e6, "--", color="tab:green", label="Discharge strain")

        ax.set_title(f"Cell {number}", loc="left")
        ax.set_ylabel("Current (A)", color="tab:blue")
        voltage_ax.set_ylabel("Voltage (V)", color="tab:purple")
        voltage_ax.tick_params(axis="y", colors="tab:purple")
        temp_ax.set_ylabel("Temperature (°C)", color="tab:orange")
        strain_ax.set_ylabel("Strain (µε)", color="tab:green")
        # Distinct margins keep the flat temperature and strain lines visible.
        temp_ax.margins(y=.20)
        strain_ax.margins(y=.40)
        ax.grid(alpha=.25)

    handles = [*ax.lines, *voltage_ax.lines, *temp_ax.lines, *strain_ax.lines]
    fig.legend(handles=handles, ncol=4, loc="upper center",
               bbox_to_anchor=(.5, .957), frameon=False)
    fig.suptitle(f"Charge and discharge · Cycle {cycle}", y=.992)
    axes[-1].set_xlabel("Elapsed time (s), charge and discharge shown back-to-back")
    output = images / f"cycle_overview_{figure_number:02d}.png"
    fig.savefig(output, dpi=180)
    plt.close(fig)
    print(f"Cycle {cycle}: saved images/{output.name}")
