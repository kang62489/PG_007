# Standard library imports
import os
import sys
from glob import glob
from pathlib import Path

# Third party imports
import numpy as np
import pandas as pd
import pyabf
from PySide6.QtWidgets import QApplication
from rich import print
from scipy.signal import find_peaks
from tabulate import tabulate

# Local imports
from classes.dialog_getPath import GetPath
from classes.plot_results_for_EPFs import PlotResults

# Create app event handler
app = QApplication(sys.argv)

get_rec_directory = GetPath(
    title="Please select a folder contains .rec files", filemode="dir"
)
rec_directory = get_rec_directory.get_path()

# Constants
fs = 10000
period_of_each_frame = 50
points_of_each_frame = int(50 / (1000 / fs))
number_of_frames = int(1400)
total_points = np.int64(points_of_each_frame * number_of_frames)

# Voltage threshold for filtering
Vth = 0.1
Vrange = 0.05


def scanFiles_in_rec_directory(dirname):
    if not os.path.exists(dirname):
        return [], []

    rec_list = sorted(glob(dirname + "/*.rec"))
    abf_list = sorted(glob(os.path.join(dirname, "abfs") + "/*.abf"))
    return rec_list, abf_list


def scan_rec_contents(rec_list):
    list_of_metadata = []
    list_of_original_contents = []
    filenames = []
    timestamps = []
    for rec in rec_list:
        filenames.append(Path(rec).stem)
        with open(rec, mode="r", encoding="utf-16-LE") as f:
            content = f.read().splitlines()
            list_of_original_contents.append(content)
            metadata_start_line = 0
            for line_num, line in enumerate(content):
                if "Time" in line:
                    timestamps.append(line.split(" ")[-1])
                if "Comment:" in line:
                    metadata_start_line = line_num + 2
                    break

            metadata = content[metadata_start_line:]
            list_of_metadata.append(metadata)

    return list_of_metadata, filenames, timestamps


def convert_pairs_to_dict(list_of_pairs):
    return {
        key.strip(): value.strip()
        for key, value in (item.split(":", 1) for item in list_of_pairs)
    }


def generate_csv_table_of_recs(metalist, filenames, timestamps):
    if not metalist:
        print("No rec files is in the directory, please try again!!")
        return

    rec_summary = pd.DataFrame()

    for metadata in metalist:
        metadata_dict = convert_pairs_to_dict(metadata)
        rec_summary = pd.concat(
            [rec_summary, pd.DataFrame([metadata_dict])]
        ).reset_index(drop=True)
    rec_summary.insert(0, "Filename", filenames)
    rec_summary.insert(1, "Timestamp", timestamps)
    print(tabulate(rec_summary, headers="keys", showindex=True, tablefmt="pretty"))
    rec_summary.to_csv(
        os.path.join(rec_directory, f"{rec_directory.split('/')[-1]}_summary.csv"),
        index=False,
    )
    print("REC summary saved!")


def read_abfs(abf_list):
    if not abf_list:
        print("No abf files is in the directory, please try again!!")
        return [], [], [], []

    list_of_ID = []
    list_of_times = []
    list_of_efps = []
    list_of_frames = []
    for abf in abf_list:
        abf = pyabf.ABF(abf)
        list_of_ID.append(abf.abfID)
        list_of_times.append(abf.sweepX)
        list_of_efps.append(abf.sweepY)
        list_of_frames.append(abf.data[-1])

    return list_of_ID, list_of_times, list_of_efps, list_of_frames


def truncation(df_efps, df_frames):
    """Extract all signals within the range of imaging acquistion"""
    image_acquire_start_index = []
    for file in dataset_ID:
        image_acquire_start_index.append(
            np.where(np.round(df_frames[file], 1) >= 3.3)[0][0]
        )

    image_acquire_end_index = image_acquire_start_index + total_points
    print(image_acquire_start_index)
    print(image_acquire_end_index)

    return image_acquire_start_index, image_acquire_end_index


def scan_efps(df_efps):
    set_of_showUpFrames = []
    for col in df_efps.columns:
        showUpFrames = []
        for i in range(number_of_frames):
            peaks, properties = find_peaks(
                abs(
                    df_efps[col][
                        points_of_each_frame * i : points_of_each_frame * (i + 1)
                    ]
                ),
                height=(Vth, Vth + Vrange),
                prominence=0.1,
            )
            if len(peaks) > 0:
                showUpFrames.append(i)
        set_of_showUpFrames.append(showUpFrames)
    return set_of_showUpFrames


def extract_frames_of_interest(set_of_showUpFrames, dataset_ID, df_efps):
    if len(set_of_showUpFrames) != len(dataset_ID):
        print(
            "Error: The number of datasets and the number of showUpFrames do not match."
        )
        return 0
    if not set_of_showUpFrames[0]:
        print("Error: No showUpFrames found.")
        return 0

    set_of_efp_extraction = {}
    for lst, ID in zip(set_of_showUpFrames, dataset_ID):
        extract = []
        for frame_number in lst:
            extract.append(
                df_efps[ID][
                    points_of_each_frame * frame_number : points_of_each_frame
                    * (frame_number + 1)
                ]
            )

        set_of_efp_extraction[ID] = pd.DataFrame(
            np.column_stack(extract), columns=[f"Frame {i}" for i in lst]
        )

    return set_of_efp_extraction


# Main
rec_files, abf_files = scanFiles_in_rec_directory(rec_directory)
print("List of REC files:\n", rec_files, "\n\n")
print("List of ABF files:\n", abf_files)

metadata_list, filenames, timestamps = scan_rec_contents(rec_files)
generate_csv_table_of_recs(metadata_list, filenames, timestamps)

epfs_records = [0, 1, 2, 3, 4]
dataset_ID, dataset_time, dataset_efps, dataset_frames = read_abfs(
    [abf_files[i] for i in epfs_records]
)

df_time = pd.DataFrame(np.column_stack(dataset_time), columns=dataset_ID)
df_efps = pd.DataFrame(np.column_stack(dataset_efps), columns=dataset_ID)
df_frames = pd.DataFrame(np.column_stack(dataset_frames), columns=dataset_ID)

# print(tabulate(df_time[0:100], headers='keys', showindex=False, tablefmt="pretty"))
# print(tabulate(df_efps[0:100], headers='keys', showindex=False, tablefmt="pretty"))
# print(tabulate(df_frames[0:100], headers='keys', showindex=False, tablefmt="pretty"))

start_row, end_row = truncation(df_efps, df_frames)

df_efps_inRange = df_efps.iloc[start_row[0] : end_row[0]]
df_time_inRange = df_time.iloc[start_row[0] : end_row[0]]
df_frames_inRange = df_frames.iloc[start_row[0] : end_row[0]]

filtered_frames = scan_efps(df_efps_inRange)
for fileID, lst in zip(dataset_ID, filtered_frames):
    print(f"File: {fileID}, Frames: {lst}, Length: {len(lst)}")

set_of_efp_extractions = extract_frames_of_interest(
    filtered_frames, dataset_ID, df_efps_inRange
)

set_of_plot = {}
for ID in dataset_ID:
    set_of_plot[ID] = PlotResults(
        set_of_efp_extractions[ID], title=ID, ylim=[-1000 * (2 * Vth), 1000 * (2 * Vth)]
    )
    set_of_plot[ID].show()
app.exec()
