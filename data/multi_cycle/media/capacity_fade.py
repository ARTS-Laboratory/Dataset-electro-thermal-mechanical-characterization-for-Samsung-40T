# -*- coding: utf-8 -*-
"""
Created on Fri Apr 24 12:20:27 2026

@author: malic
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from scipy.signal import savgol_filter

# ---------------------------------------------------------
# Plot styling
# ---------------------------------------------------------
plt.rcParams.update({'font.family': 'Times New Roman'})
plt.rcParams.update({'font.size': 9})


# ---------------------------------------------------------
# Outlier removal (MAD)
# ---------------------------------------------------------
def remove_outliers_mad(y, thresh=3.5):
    y = np.array(y)
    median = np.median(y)
    mad = np.median(np.abs(y - median))
    if mad == 0:
        return y, np.ones_like(y, dtype=bool)
    z = 0.6745 * (y - median) / mad
    mask = np.abs(z) < thresh
    return y[mask], mask


# ---------------------------------------------------------
# Linear regression segment fit
# ---------------------------------------------------------
def fit_segment(x, y):
    model = LinearRegression().fit(x.reshape(-1, 1), y)
    slope = model.coef_[0]
    intercept = model.intercept_
    y_pred = model.predict(x.reshape(-1, 1))
    return slope, intercept, y_pred


# ---------------------------------------------------------
# Knee point detection (curvature-based)
# ---------------------------------------------------------
def detect_knee_point(cycles, caps):
    if len(caps) < 25:
        # too few points for robust smoothing; just return min capacity
        idx = np.argmin(caps)
        return cycles[idx], caps[idx], idx

    # Smooth the curve
    y_smooth = savgol_filter(caps, window_length=21, polyorder=3)

    # First derivative
    dy = np.gradient(y_smooth)

    # Second derivative (curvature)
    d2y = np.gradient(dy)

    # Knee = max curvature magnitude
    knee_idx = np.argmax(np.abs(d2y))

    return cycles[knee_idx], caps[knee_idx], knee_idx


# ---------------------------------------------------------
# Compute capacity from a single discharge file
# ---------------------------------------------------------
def compute_discharge_capacity_from_file(file_path, skiprows=24):
    """
    Assumes:
      - time in first column (seconds)
      - current in second column (A)
      - tab-delimited .lvm-like file
      - skiprows: header lines before numeric data
    """
    df = pd.read_csv(file_path, delimiter="\t", skiprows=skiprows, header=None)
    time = df.iloc[:, 0].values
    current = np.abs(df.iloc[:, 1].values)

    # Integrate |I| dt / 3600 → Ah
    Q_Ah = np.trapezoid(current, time) / 3600.0

    # Normalize by 0.03 to get "nominal capacity (%)" scale like your example
    Q_nominal = Q_Ah / 0.04

    return Q_nominal


# ---------------------------------------------------------
# Load all discharge capacities for one cell
# ---------------------------------------------------------
def load_cell_discharge_capacities(cell_id_str, data_folder, max_cycle=1300, skiprows=24):
    """
    cell_id_str: e.g. "1" for files like "1_DischargeCycle1.lvm"
    data_folder: folder containing all *_DischargeCycle*.lvm files
    """
    capacities = []
    cycles = []

    for file_name in os.listdir(data_folder):
        if not file_name.endswith(".lvm"):
            continue
        if f"{cell_id_str}_DischargeCycle" not in file_name:
            continue

        try:
            # Extract cycle number from pattern like "1_DischargeCycle3.lvm"
            part = file_name.split("DischargeCycle")[1]
            cycle_number = int(part.split(".")[0])
        except Exception:
            continue

        if cycle_number > max_cycle:
            continue

        file_path = os.path.join(data_folder, file_name)
        try:
            cap_nominal = compute_discharge_capacity_from_file(
                file_path, skiprows=skiprows
            )
            capacities.append(cap_nominal)
            cycles.append(cycle_number)
        except Exception:
            # skip bad files
            continue

    cycles = np.array(cycles)
    capacities = np.array(capacities)

    if len(cycles) == 0:
        return np.array([]), np.array([])

    # Sort by cycle
    idx = np.argsort(cycles)
    return cycles[idx], capacities[idx]


# ---------------------------------------------------------
# Multi-cell overlay plot with knee detection + segments
# ---------------------------------------------------------
def plot_multi_cell_capacity(cell_map, data_folder):
    """
    cell_map: dict like {"cell1": "1", "cell2": "2", ...}
              where value is the numeric prefix in filenames.
    data_folder: folder containing raw discharge .lvm files.
    """

    breakpoints = [0, 100, 200, 300, 400, 500, 600, 700, 800, 900,1000,1100,1200,1300]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9, 4.8),
        gridspec_kw={"height_ratios": [2, 1]},
    )

    all_slopes = {}
    all_cumdeg = {}

    for cell_label, cell_id_str in cell_map.items():
        cycles, caps = load_cell_discharge_capacities(
            cell_id_str, data_folder, max_cycle=1300, skiprows=24
        )

        if len(cycles) == 0:
            print(f"No valid discharge data found for {cell_label}")
            continue

        # Remove outliers
        caps_clean, mask = remove_outliers_mad(caps)
        cyc_clean = cycles[mask]

        # Scatter plot
        scatter = ax1.scatter(cyc_clean, caps_clean, s=1, label=cell_label)
        color = scatter.get_facecolor()[0]

        # Knee point detection
        knee_cycle, knee_cap, knee_idx = detect_knee_point(cyc_clean, caps_clean)
        ax1.scatter(
            knee_cycle,
            knee_cap,
            s=40,
            color=color,
            edgecolor="k",
            zorder=5,
        )
        ax1.text(
            knee_cycle,
            knee_cap,
            f"  knee @ {int(knee_cycle)}",
            fontsize=7,
        )

        # Segment fitting
        slopes = []
        cumdeg = []
        Q0 = caps_clean[0]

        for i in range(len(breakpoints) - 1):
            start = breakpoints[i]
            end = breakpoints[i + 1]

            seg_mask = (cyc_clean >= start) & (cyc_clean < end)
            x_seg = cyc_clean[seg_mask]
            y_seg = caps_clean[seg_mask]

            if len(x_seg) < 5:
                slopes.append(np.nan)
                cumdeg.append(np.nan)
                continue

            slope, intercept, y_pred = fit_segment(x_seg, y_seg)
            slopes.append(slope)
            cumdeg.append(Q0 - y_seg[-1])

            # ax1.plot(x_seg, y_pred, linewidth=1.2, color=color)

        all_slopes[cell_label] = slopes
        all_cumdeg[cell_label] = cumdeg

    # Vertical lines
    for bp in breakpoints[1:-1]:
        ax1.axvline(bp, color="k", linestyle="--", linewidth=0.5)

    ax1.set_ylabel("nominal capacity (%)")
    ax1.grid(True)
    ax1.set_axisbelow(True)
    ax1.legend(framealpha=1, markerscale=3)

    # ---------------------------------------------------------
    # Panel 2: slopes
    # ---------------------------------------------------------
    seg_ids = np.arange(1, len(breakpoints))
    width = 0.25

    for i, (cell_label, slopes) in enumerate(all_slopes.items()):
        bars = ax2.bar(seg_ids + i * width, slopes, width=width, label=cell_label)

        # Add cumulative degradation labels
        for j, bar in enumerate(bars):
            cum_val = all_cumdeg[cell_label][j]
            if not np.isnan(cum_val):
                ax2.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    f"{cum_val:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=7,
                )

    ax2.set_xticks(seg_ids + width)
    ax2.set_xticklabels(
        [f"{breakpoints[i]}–{breakpoints[i+1]}" for i in range(len(breakpoints) - 1)]
    )
    ax2.set_ylabel("degradation rate (slope)")
    ax2.grid(True, axis="y", linestyle="--", linewidth=0.5)
    ax2.legend()

    plt.tight_layout()
    plt.show()
    plt.savefig("capacity.png", dpi=300, bbox_inches="tight")

# ---------------------------------------------------------
# RUN IT
# ---------------------------------------------------------
if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Folder containing raw discharge .lvm files like:
    # 1_DischargeCycle1.lvm, 1_DischargeCycle2.lvm, ...
    # 2_DischargeCycle1.lvm, 2_DischargeCycle2.lvm, ...
    data_folder = r"c:\users\malic\Desktop\test0\discharge"
 # or point this to your actual folder

    # Map logical cell names to numeric prefixes in filenames
    cell_map = {
        "cell1": "1",
        "cell2": "2",
        "cell3": "3",
        # add more if needed, e.g. "cell3": "3"
    }

    plot_multi_cell_capacity(cell_map, data_folder)
