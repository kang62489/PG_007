# Standard library imports
from pathlib import Path

# Third party imports
import numpy as np
import pandas as pd
import pyabf
from rich.console import Console
from scipy.signal import find_peaks
from tabulate import tabulate

console = Console()
abf_path = Path("E:/PRJ_Striatal_ACh_Dynamics/Data/2025_01_01/abfs/")

abf_list = ["2025_01_01-0037.abf"]

key_frames = pd.DataFrame()

for abf_name in abf_list:
    # load abf file
    abf = pyabf.ABF(abf_path / abf_name)

    # find actual start time of recording
    time = abf.sweepX
    data = abf.data

    diffs = np.diff(data[3])
    t_start_index = (
        np.where(diffs > 1)[0][0]
        if np.any(diffs > 1)
        else console.print("No start time found")
    )

    t_end_index = (
        np.where(diffs < -1)[0][0]
        if np.any(diffs < -1)
        else console.print("No end time found")
    )

    # Find peaks (neuronal spikes) in the specified time range
    signal_segment = data[0][t_start_index:t_end_index]
    time_segment = time[t_start_index:t_end_index]

    # Detect peaks with parameters suitable for neuronal spikes
    peaks, properties = find_peaks(
        signal_segment,
        height=-20,  # Minimum spike height (adjust based on your data)
        distance=50,  # Minimum distance between spikes (in data points)
        prominence=10,  # Minimum prominence to distinguish from noise
    )

    # Convert peak indices back to original time indices
    peak_indices = peaks + t_start_index
    peak_times = time[peak_indices]
    peak_amplitudes = data[0][peak_indices]

    console.print(f"Acquisition start at {time[t_start_index + 1]}")
    console.print(f"Acquisition end at {time[t_end_index + 1]}")
    console.print(f"Found {len(peaks)} spikes between start and end times")
    console.print(f"Spike times: {peak_times}")
    console.print(f"Spike amplitudes: {peak_amplitudes}")

    actual_peak_time_in_ms = 1000 * (peak_times - time[t_start_index + 1])
    console.print(f"act_time_points: {actual_peak_time_in_ms} (ms)")
    frame_number_contains_spike = np.floor(np.array(actual_peak_time_in_ms) / 50)
    key_frames[f"{abf_name.strip('.abf')}"] = frame_number_contains_spike.astype(int)

print(tabulate(key_frames, headers="keys", showindex=False, tablefmt="pretty"))
