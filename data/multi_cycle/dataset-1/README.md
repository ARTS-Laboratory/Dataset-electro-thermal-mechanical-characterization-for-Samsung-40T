# Dataset-1

- **Test:** 1C charge and 1C discharge, with the three cells cycled independently
- **Dates:** 1/6/2026 – 6/5/2026
- **Cells:** Three Samsung 40T cells (4.0 Ah nominal), labeled `cell_1`, `cell_2`, and `cell_3`
- **Cell source:** Purchased from [Battery Junction](https://www.batteryjunction.com/). The cells most likely came from the 5/29/2025 order, about seven months before testing began. An earlier 2024 order is also possible. The batch and manufacture dates are unconfirmed
- **Charge:** CC at approximately 4 A (1C) to 4.2 V, then CV at 4.2 V until current fell to approximately 0.15 A
- **Discharge:** CC at approximately 4 A (1C) with a nominal cutoff of 2.5 V
- **Cycles:** Cell 1 has 1,166 discharge traces. Cell 2 has 706 traces through cycle 707 because cycle 282 contains only one reading. Cell 3 has 769 traces, with cycle 769 ending partway through discharge
- **Channels:** Elapsed time (s), cell voltage (V), current (A), temperature (°C), and strain (m/m), in that column order. The typical sampling interval was 1.0–1.3 s
- **Cycler:** One ITECH IT-M3412 bidirectional DC power supply per cell. [Cycler hardware and test setup](https://github.com/ARTS-Laboratory/Battery-Lab-Hardware/tree/main/cyclers/three-cell-independent-convection-itech-3412)
- **Capacity:** Integrating discharge current over time gives approximately 4.00 Ah for all three cells on cycle 1. Later recorded capacities were 3.07 Ah for cell 1 at cycle 1,166, 2.56 Ah for cell 2 at cycle 707, and 3.28 Ah for cell 3 at cycle 768, its last cycle before the partial discharge
- **Files:** Tab-separated LabVIEW files (`.lvm`) in `data/cycling/cell_N/charging_data/` and `data/cycling/cell_N/discharge_data/`. Filenames identify the cell, cycle number, and phase (`ChargeCycle`, `ChargeWait`, `DischargeCycle`, or `DischargeWait`)
- **Notes:** Every discharge file with multiple samples repeats one strain value and one temperature value throughout the file. Both values can change between cycles. These channels therefore support cycle-to-cycle comparisons only. A flat trace does not establish that the cell’s strain or temperature stayed constant during discharge

<p align="center">
<img src="data/cycling/images/capacity_vs_cycle.png" title="Dataset 1 capacity" alt="dataset-1 discharge capacity vs cycle" width="600"/>
</p>
<p align="center">
Discharge capacity for each cycle. The scattered low points are interrupted cycles.
</p>

<p align="center">
<img src="data/cycling/images/cycle_overview_02.png" title="Dataset 1 cycle 88" alt="dataset-1 cycle 88 profiles" width="600"/>
</p>
<p align="center">
Current, voltage, temperature, and strain for cycle 88, with the 60 minute rest between charge and discharge.
</p>


<p align="center">
<img src="data/cycling/images/cycle_overview_02.png" title="Dataset 1 cycle 88" alt="dataset-1 cycle 88 profiles" width="600"/>
</p>
<p align="center">
Current, voltage, temperature, and strain for cycle 88, with the 60 minute rest between charge and discharge.
</p>

<p align="center">
<img src="media/IMG_0538.jpeg" title="Dataset 1 cycle 88" alt="dataset-1 cycle 88 profiles" width="600"/>
</p>
<p align="center">
Three cylindrical cells mounted and wired for hoop strain measurements during cycling. The cells shown aare 18650-format cells. The same test board was used for the 21700-format Samsung 40T cells in Dataset 1.
</p>
