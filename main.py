import cv2
import os
import glob
import tkinter as tk
from tkinter import filedialog
from judge_clip_renamer import get_players_from_frame, get_player_from_frame, rename_video
import logging

root = tk.Tk()
root.withdraw()
parent_dir_basename = None
local_output = None
chosen_frame = 2000
tournament_name = ''
log_filename = ''
logger = None

os.makedirs(f'{os.path.dirname(__file__)}/output', exist_ok=True)

nametag_choice = input("Side nametag (1) or front nametag (2), (c)/(q) or (Esc key) to cancel: ")
if nametag_choice == 'c' or nametag_choice == 'q' or nametag_choice == '\x1b':  # '\x1b' is the Escape key
    exit()

dir_path = filedialog.askdirectory(
    title="Select a (judge clip) directory"
)



def get_parent_directory():
    global parent_dir_basename, tournament_name
    parent_dir = os.path.abspath(os.path.join(dir_path, os.pardir))
    parent_dir_basename = os.path.basename(parent_dir)
    is_judge_clips_dir = True

    while is_judge_clips_dir:
        if parent_dir_basename == 'Judge clips':
            parent_dir = os.path.abspath(os.path.join(parent_dir, os.pardir))
            parent_dir_basename = os.path.basename(parent_dir)

        is_judge_clips_dir = False
    parent_dir_basename = parent_dir_basename.replace(" ", "_")
    os.makedirs(f"{os.path.dirname(__file__)}/output/{parent_dir_basename}", exist_ok=True)
    tournament_name = parent_dir_basename

get_parent_directory()

def process_video_frame(full_vid_path, output_subfolder, file_name):
    global chosen_frame
    frame_to_process = None
    vid = cv2.VideoCapture(full_vid_path)
    chosen_frame = int(vid.get(cv2.CAP_PROP_FRAME_COUNT) * 0.75)  # Start at 75% of the video length
    
    # Fast-forward optimization: Jump straight to frame 350 instead of reading 1-249
    while chosen_frame >= 0:
        vid.set(cv2.CAP_PROP_POS_FRAMES, chosen_frame)
        success, frame = vid.read()
        if success:
            logger.info(f"Chosen video frame: {chosen_frame}")
            frame_to_process = frame.copy()
            vid.release()
            break
        else:
            chosen_frame -= 50
            logger.warning(f"Failed to grab frame from {file_name}. Lowering frame number. Current frame: {chosen_frame}")
            if chosen_frame < 0:
                logger.warning("No frames could be read from the video.")
                vid.release()
                break

    if frame_to_process is not None:
        height, width = frame_to_process.shape[:2]
        output_file = os.path.join(output_subfolder, f"{os.path.splitext(file_name)[0]}")
        # old side nametag processing
        if nametag_choice == '1':
            p1_x1, p1_x2 = int(width*0), int(width*0.4) # Player 1 width
            p2_x1, p2_x2 = int(width*0.7), int(width*1.0) # Player 2 width
            y1, y2 = int(height*0), int(height*1.0) # Player 1 & 2 height

            cropped_p1 = frame_to_process[y1:y2, p1_x1:p1_x2]
            cropped_p2 = frame_to_process[y1:y2, p2_x1:p2_x2]

            rotated_neg_ninety = cv2.rotate(cropped_p1, cv2.ROTATE_90_COUNTERCLOCKWISE)
            rotated_ninety = cv2.rotate(cropped_p2, cv2.ROTATE_90_CLOCKWISE)

            # cropping and naming logic
            player1 = get_player_from_frame(rotated_neg_ninety, "p1", output_subfolder, logger, full_vid_path)
            player2 = get_player_from_frame(rotated_ninety, "p2", output_subfolder, logger, full_vid_path)
            # cv2.imwrite(f"{output_file}_p1.jpg", cropped_neg_ninety)
            # cv2.imwrite(f"{output_file}_p2.jpg", cropped_ninety)
            rename_video(logger, player1, player2, full_vid_path)

        # new front nametag processing
        elif nametag_choice == '2':
            x1, x2 = int(width*0.0), int(width*1.0)
            y1, y2 = int(height*0.55), int(height*1.0)
            cropped_frame = frame_to_process[y1:y2, x1:x2]
            get_players_from_frame(cropped_frame, output_subfolder, logger, full_vid_path) # Rename video function is already included
            # cv2.imwrite(f"{output_file}.jpg", cropped_frame)
        logger.info(f"Done with video frame extraction {os.path.basename(full_vid_path)}")
    
def setup_logger(log_filename):
    global logger
    logger = logging.getLogger("judge_clip_renamer")
    logger.propagate = False

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    formatter = logging.Formatter("%(asctime)s - [%(levelname)s]:: %(message)s")
    file_handler = logging.FileHandler(log_filename, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
    
def get_sub_directories():
    global local_output, log_filename, tournament_name
    local_output = f"{os.path.dirname(__file__)}/output/{parent_dir_basename}"
    items = os.listdir(dir_path)
    items.sort() # Sort file names from A-Z / 0-100
    # Go through all items in chosen directory
    for item in items:
        full_item_path = os.path.join(dir_path, item)
        
        # If item is a directory continue with code
        if os.path.isdir(full_item_path):
            # remove empty spaces for safety
            sub_dir_basename = item.replace(" ", "_")
            log_filename = f"{os.path.dirname(__file__)}/logs/{tournament_name}-{sub_dir_basename}.log"
            # Create log per Stadium
            logger = setup_logger(log_filename)

            videos = glob.glob(os.path.join(full_item_path, "*.*"))
            videos.sort(key=lambda x: os.path.basename(x))  # Sort by filename
            subdir_output = os.path.join(local_output, sub_dir_basename)
            os.makedirs(f"{local_output}/{sub_dir_basename}", exist_ok=True)
            os.makedirs(f"{os.path.dirname(__file__)}/reversal/{parent_dir_basename}", exist_ok=True)
            try:
                with open(f"{os.path.dirname(__file__)}/reversal/{parent_dir_basename}/{sub_dir_basename}.csv", "w") as f: # Add a reversal file
                    f.write("old-filename;current-filename\n")
            except FileExistsError:
                logger.warning(f"Reversal file already exists for {parent_dir_basename} - {sub_dir_basename}.")

            # Go through all "videos" through the sub directories
            for video in videos:
                basename = os.path.basename(video)
                # full_vid_path = os.path.join(full_item_path, video)

                # If item is a video file, then extract frames
                # if os.path.isfile(full_vid_path) and video != "desktop.ini":
                if os.path.isfile(video) and basename != "desktop.ini":
                    process_video_frame(video, subdir_output, basename)
            #break  # Remove this break to process all subdirectories
            logger.info(f"Done with {item} files")
        elif os.path.isfile(full_item_path) and item != "desktop.ini":
            tournament_name = os.path.basename(os.path.dirname(os.path.dirname(dir_path))) # The parent folder of judge clips
            dir_basename = os.path.basename(dir_path)
            sub_dir_basename = dir_basename.replace(" ", "_")
            log_filename = f"{os.path.dirname(__file__)}/logs/{tournament_name}-{sub_dir_basename}.log"
            try:
                with open(f"{os.path.dirname(__file__)}/reversal/{tournament_name}/{sub_dir_basename}.csv", "w") as f: # Add a reversal file
                    f.write("old-filename;current-filename\n")
            except FileExistsError:
                logger.warning(f"Reversal file already exists for {tournament_name} - {sub_dir_basename}.")
            logger = setup_logger(log_filename)
            img_output_path = os.path.join(local_output, dir_basename)
            os.makedirs(img_output_path, exist_ok=True)
            # print(img_output_path)
            process_video_frame(full_item_path, img_output_path, item)
    logger.info("Done with all")
    
get_sub_directories()