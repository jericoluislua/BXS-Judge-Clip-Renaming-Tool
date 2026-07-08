import csv
import glob
import os
import logging
from tkinter import filedialog

tournament_name = ''
log_file = None
file_names = []

print("Select the directory containing the judge clips:")
dir_path = filedialog.askdirectory(
    title="Select a (judge clip) directory"
)
print(f"Selected directory: {dir_path}")

print("Select the reversal file (CSV):")
reversal_file = filedialog.askopenfile(
    title="Select a reversal file",
    filetypes=[("CSV files", "*.csv")]
)
print(f"Selected reversal file: {reversal_file.name}")


def get_tournament_name():
    global tournament_name
    parent_dir = os.path.abspath(os.path.join(dir_path, os.pardir))
    parent_dir_basename = os.path.basename(parent_dir)
    is_judge_clips_dir = True

    while is_judge_clips_dir:
        if parent_dir_basename == 'Judge clips':
            parent_dir = os.path.abspath(os.path.join(parent_dir, os.pardir))
            parent_dir_basename = os.path.basename(parent_dir)

        is_judge_clips_dir = False
    tournament_name = parent_dir_basename.replace(" ", "_")

def get_file_names_in_reversal():
    with open(reversal_file.name, 'r') as rf:
        names = csv.reader(rf, delimiter=';')
        for row in names:
            if row[0] != "old-filename" and row[1] != "current-filename":
                file_names.append({
                    "old_file_name": row[0],
                    "current_file_name": row[1]})

def reverse_file_names(full_item_path):
    global file_names
    videos = glob.glob(os.path.join(full_item_path, "*.*"))
    videos.sort(key=lambda x: os.path.basename(x))  # Sort by filename
    for video in videos:
        video_basename = os.path.basename(video)
        for name_pair in file_names:
            if video_basename == name_pair["current_file_name"]:
                old_file_path = os.path.join(full_item_path, name_pair["old_file_name"])
                current_file_path = os.path.join(full_item_path, name_pair["current_file_name"])
                if os.path.exists(current_file_path):
                    os.rename(current_file_path, old_file_path)
                    log_file.info(f"Renamed {os.path.basename(current_file_path)} to {os.path.basename(old_file_path)}")
                else:
                    log_file.warning(f"File {os.path.basename(current_file_path)} does not exist. Cannot rename.")

def get_sub_directory():
    global log_file, tournament_name
    items = os.listdir(dir_path)
    items.sort()
    reversal_file_name = os.path.basename(reversal_file.name.split('.')[0])
    for item in items:
        print("Sub directories found:", item)
        full_item_path = os.path.join(dir_path, item)

        # If item is a directory continue with code
        if os.path.isdir(full_item_path):
            if item == reversal_file_name:
                sub_dir_basename = item.replace(" ", "_")
                log_filename = os.path.join(os.path.dirname(__file__),
                                            "logs",
                                            f"{tournament_name}-{sub_dir_basename}.log"
                                            )
                log_file = logging.getLogger(log_filename)
                log_file.setLevel(logging.INFO)
                handler = logging.FileHandler(log_filename, mode='a')
                formatter = logging.Formatter("%(asctime)s - [%(levelname)s] - REVERSAL:: %(message)s")
                handler.setFormatter(formatter)
                log_file.addHandler(handler)
                log_file.info(f"Selected tournament: {tournament_name}")
                log_file.info(f"Selected reversal file: {reversal_file.name}")

                reverse_file_names(full_item_path)

                break
        elif os.path.isfile(full_item_path) and item != "desktop.ini":
            tournament_name = os.path.basename(os.path.dirname(os.path.dirname(dir_path))) # The parent folder of judge clips
            dir_basename = os.path.basename(dir_path)
            sub_dir_basename = dir_basename.replace(" ", "_")
            if os.path.basename(os.path.dirname(item)) == reversal_file_name:
                log_filename = os.path.join(os.path.dirname(__file__),
                                            "logs",
                                            f"{tournament_name}-{sub_dir_basename}.log"
                                            )
                log_file = logging.getLogger(log_filename)
                log_file.setLevel(logging.INFO)
                handler = logging.FileHandler(log_filename, mode='a')
                formatter = logging.Formatter("%(asctime)s - [%(levelname)s] - REVERSAL:: %(message)s")
                handler.setFormatter(formatter)
                log_file.addHandler(handler)
                log_file.info(f"Selected tournament: {tournament_name}")
                log_file.info(f"Selected reversal file: {reversal_file.name}")

                reverse_file_names(full_item_path)

                break

get_file_names_in_reversal()
get_tournament_name()
get_sub_directory()