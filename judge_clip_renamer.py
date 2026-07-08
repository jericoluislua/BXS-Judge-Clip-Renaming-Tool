from paddleocr import PaddleOCR
import os
from thefuzz import fuzz, process
from matplotlib import pyplot as plt
import logging

# gpu_available  = paddle.device.is_compiled_with_cuda()
# print("GPU available:", gpu_available)
# paddle.utils.run_check()

ocr = PaddleOCR(
text_detection_model_name="PP-OCRv5_server_det", # to test
text_recognition_model_name="PP-OCRv5_server_rec", # to test
use_doc_orientation_classify=False,    
use_doc_unwarping=False,    
use_textline_orientation=False,
enable_mkldnn=False,
text_det_unclip_ratio=2.1,
lang="en")

names_list_files = [
    nlf for nlf in os.listdir(f'{os.path.dirname(__file__)}/names_list')
    if os.path.isfile(os.path.join(f'{os.path.dirname(__file__)}/names_list', nlf))
]
prompt = "Choose where to get the names from: \n"

for i, names_list_file in enumerate(names_list_files, start=1):
    prompt += f"({i}) {os.path.splitext(names_list_file)[0]}\n"

choice = input(prompt + "(c/q) quit\n> ").strip().lower()
if choice == 'c' or choice == 'q':  # '\x1b' is the Escape key
    exit()

choice = int(choice)
selected_names_list_file = os.path.join(f'{os.path.dirname(__file__)}/names_list', names_list_files[choice - 1])

selected_names_list_file = os.path.join(f'{os.path.dirname(__file__)}/names_list', names_list_files[choice - 1])
print(f"Selected: {selected_names_list_file}")


# file = open(f'{os.path.dirname(__file__)}/names_list.txt', 'r')
name_replacement_pairs = [(" ", "_"), ("\n", ""), (".", ""), ("&", "n"), ("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Å«", "u"), ("#", "_"), ("Ã¤", "ae"), ("Ã¶", "oe"), ("Ã¼", "ue")]
names_list = []


def name_cleaner(name):
    for to_replace, replacement in name_replacement_pairs:
        name = name.replace(to_replace, replacement)
    return name


with open(f'{selected_names_list_file}', 'r') as selected_names_list_file:
    for name in selected_names_list_file:
        name = name_cleaner(name)
        names_list.append(name.strip())
selected_names_list_file.close()

def get_players_from_frame(frame, output_subfolder, logger, full_vid_path=None):
    result = ocr.predict(frame)
    for res in result:
        # res.print()
        res.save_to_img(f"{output_subfolder}/{os.path.splitext(os.path.basename(full_vid_path))[0]}_ocr.jpg")
        res.save_to_json(f"{output_subfolder}/{os.path.splitext(os.path.basename(full_vid_path))[0]}_ocr.json")

    if isinstance(result, list) and len(result) > 0:
        data = result[0]
        
        texts = data.get("rec_texts", [])
        scores = data.get("rec_scores", [])
        coords = data.get("rec_boxes", [])

        if len(texts) > 0:
            paired_results = []
            for i in range(len(texts)):
                if scores[i] < 0.75:
                    continue  # Skip low-confidence results

                paired_results.append({
                    "text": texts[i],
                    "score": scores[i],
                    "x_min": coords[i][0],
                    "x_max": coords[i][2],
                    "y_min": coords[i][1],
                    "y_max": coords[i][3],
                    "height": coords[i][3] - coords[i][1]
                })

            # We use a lambda to tell Python to sort by the 'y_max' key
            paired_results.sort(key=lambda x: x["y_max"], reverse=True)
            merged_player_names = []

            # paired_results = [item for item in paired_results if item["x_min"] >= 200 and 200 >= item["height"] > 49]
            paired_results = [item for item in paired_results if (item["score"] >= 0.75)]
            while paired_results:
                # Move the first item from paired_results to current
                current = paired_results.pop(0)

                on_same_line = [
                    # item for (item in paired_results) is item appended to on_same_line if the condition is true
                    item for item in paired_results
                    # Check if y_max of current and item are close enough to be on the same line
                    # Also check if x_min of current and item are close enough to be considered part of the same name
                    if abs(current["y_max"] - item["y_max"]) < 25 and
                    (abs(current["x_min"] - item["x_min"]) < 120 or abs(item["x_min"] - current["x_max"]) < 120)
                ]
                
                for other in on_same_line:
                    # Merge logic
                    if other["x_min"] < current["x_min"]:
                        current["text"] = f"{other['text']}_{current['text']}"
                    else:
                        current["text"] = f"{current['text']}_{other['text']}"
                    
                    # Update current to be the "master" box for this line
                    current["x_min"] = min(current["x_min"], other["x_min"])
                    current["x_max"] = max(current["x_max"], other["x_max"])
                    current["y_min"] = min(current["y_min"], other["y_min"])
                    current["y_max"] = max(current["y_max"], other["y_max"])
                    current["scores"] = max(current["score"], other["score"])
                    # Remove the 'other' item from paired_results so we don't process it again
                    paired_results.remove(other)

                merged_player_names.append(current)
                
            for item in merged_player_names:
                item["center_x"] = (item["x_min"] + item["x_max"]) / 2
            # merged_player_names.sort(key=lambda x: x["y_max"], reverse=True)
            # players = merged_player_names[:2]
            # players.sort(key=lambda x: x["x_min"])

            frame_center = frame.shape[1] / 2
            left_candidates = [
                item for item in merged_player_names
                if item["center_x"] < frame_center
            ]

            right_candidates = [
                item for item in merged_player_names
                if item["center_x"] >= frame_center
            ]

            left_candidates.sort(key=lambda x: x["y_max"], reverse=True)
            right_candidates.sort(key=lambda x: x["y_max"], reverse=True)
            player1 = None
            player2 = None
            p1_choices = []
            p2_choices = []

            for p1 in left_candidates:
                matched_name, ratio = match_name(name_cleaner(p1["text"]).strip(), "player1", logger)
                print('p1', p1["text"], matched_name, ratio)
                logger.info(f"p1 {p1['text']}, {matched_name}, {ratio}")
                if ratio >= 85:
                    p1_choices.append({"name": matched_name, "ratio": ratio})
                
            p1_choices.sort(key=lambda x: x["ratio"], reverse=True)
            if p1_choices:
                player1 = name_cleaner(p1_choices[0]['name']).strip()
                print(f"Chosen player 1: {player1} with ratio {p1_choices[0]['ratio']}")
                logger.info(f"Chosen player 1: {player1} with ratio {p1_choices[0]['ratio']}")
            else:
                player1 = "player1"
                

            for p2 in right_candidates:
                matched_name, ratio = match_name(name_cleaner(p2["text"]).strip(), "player2", logger)
                print('p2', p2["text"], matched_name, ratio)
                logger.info(f"p2 {p2['text']}, {matched_name}, {ratio}")
                if ratio >= 85:
                    p2_choices.append({"name": matched_name, "ratio": ratio})
                
            p2_choices.sort(key=lambda x: x["ratio"], reverse=True)
            if p2_choices:
                player2 = name_cleaner(p2_choices[0]['name']).strip()
                print(f"Chosen player 2: {player2} with ratio {p2_choices[0]['ratio']}")
                logger.info(f"Chosen player 2: {player2} with ratio {p2_choices[0]['ratio']}")
            else:
                player2 = "player2"


            rename_video(logger, player1, player2, full_vid_path)
        
        else:
            logger.warning("No text detected.")
    else:
        logger.warning("Result list is empty.")


def get_player_from_frame(frame, p, output_subfolder, logger, full_vid_path=None):

    result = ocr.predict(frame)

    if not result:
        return f"Unknown {p}"
    
    # for res in result:
        # res.print()
        # res.save_to_img(f"{output_subfolder}\\{os.path.splitext(os.path.basename(full_vid_path))[0]}_{p}_ocr.jpg")
        # res.save_to_json(f"{output_subfolder}\\{os.path.splitext(os.path.basename(full_vid_path))[0]}_{p}_ocr.json")

    if isinstance(result, list) and len(result) > 0:
        data = result[0]
        
        texts = data.get("rec_texts", [])
        coords = data.get("rec_boxes", [])
        scores = data.get("rec_scores", [])

        if len(texts) > 0:
            paired_results = []
            for i in range(len(texts)):
                # if p == "p1":
                #     player = match_name(texts[i], "p1", logger)
                #     return player
                # elif p == "p2":
                #     player = match_name(texts[i], "p2", logger)
                #     return player
                paired_results.append({
                    "text": texts[i],
                    "score": scores[i],
                    "x_min": coords[i][0],
                    "x_max": coords[i][2],
                    "y_max": coords[i][3]
                })

            # We use a lambda to tell Python to sort by the 'y_max' key
            paired_results.sort(key=lambda x: x["y_max"], reverse=True)

            merged_player_names = []

            paired_results = [item for item in paired_results if item["x_min"] >= 300]
            while paired_results:
                # Move the first item from paired_results to current
                current = paired_results.pop(0)

                on_same_line = [
                    # item for (item in paired_results) is item appended to on_same_line if the condition is true
                    item for item in paired_results
                    # Check if y_max of current and item are close enough to be on the same line
                    # Also check if x_min of current and item are close enough to be considered part of the same name
                    if abs(current["y_max"] - item["y_max"]) < 25 and
                    (abs(current["x_min"] - item["x_min"]) < 80 or abs(item["x_min"] - current["x_max"]) < 80)
                ]
                
                for other in on_same_line:
                    # Merge logic
                    if other["x_min"] < current["x_min"]:
                        current["text"] = f"{other['text']}_{current['text']}"
                    else:
                        current["text"] = f"{current['text']}_{other['text']}"
                    
                    # Update current to be the "master" box for this line
                    current["x_min"] = min(current["x_min"], other["x_min"])
                    # Remove the 'other' item from paired_results so we don't process it again
                    paired_results.remove(other)
                merged_player_names.append(current)

            merged_player_names.sort(key=lambda x: x["y_max"], reverse=True)
            players = merged_player_names[:2]
            if len(players) > 0:
                player = players[0]["text"]
                if p == "p1":
                    player = match_name(player.replace(" ", "_"), "player1", logger)
                    logger.info(f"Player 1: {player}")
                if p == "p2":
                    player = match_name(player.replace(" ", "_"), "player2", logger)
                    logger.info(f"Player 2: {player}")
            else: # If player.length is 0
                if p == "p1":
                    player = match_name('Player_1', "player1", logger)
                    logger.warning('No players found, defaulting to Player 1')
                if p == "p2":
                    player = match_name('Player_2', "player2", logger)
                    logger.warning('No players found, defaulting to Player 2')
            return player
        else:
            logger.warning("No text detected.")
    else:
        logger.warning("Result list is empty.")
    
def rename_video(logger, player1=None, player2=None, full_vid_path=None):
    parent_dir_basename = ''
    sub_dir_basename = ''

    path = os.path.dirname(full_vid_path)
    old_filename = os.path.basename(full_vid_path)
    extension = os.path.splitext(full_vid_path)[1]
    if full_vid_path:

        parent_dir_basename = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(full_vid_path))))
        parent_dir_basename = parent_dir_basename.replace(" ", "-")
        sub_dir_basename = os.path.basename(os.path.dirname(full_vid_path))
        sub_dir_basename = sub_dir_basename.replace(" ", "-")

        if player1 and player2:
            vidname = f"{player1}-{player2}"
            logger.info(f"{player1}-{player2}")
        elif player1:
            vidname = f"{player1}-player2"
            logger.info(f"{player1}-player2")
        elif player2:
            vidname = f"player1-{player2}"
            logger.info(f"player1-{player2}")
        else:
            logger.warning("No player names found, skipping renaming.")
            return
        
        counter = 1

        new_filename = f"{vidname}-{counter}{extension}"
        new_filepath = os.path.join(path, new_filename)

        while os.path.exists(new_filepath):
            counter += 1
            logger.info("File already exists, adding +1 to counter")
            new_filename = f"{vidname}-{counter}{extension}"
            new_filepath = os.path.join(path, new_filename)

        logger.info("Added reversal entry", extra={"old_filename": old_filename, "new_filename": new_filename})
        with open(f"{os.path.dirname(__file__)}/reversal/{parent_dir_basename}/{sub_dir_basename}.csv", "a") as f: # Fill in reversal file
                f.write(f"{old_filename};{new_filename}\n")
                
        try:
            os.rename(full_vid_path, new_filepath)
        except PermissionError:
            logger.exception(f"Permission denied when trying to rename {full_vid_path}. Skipping this video.")
    else:
        logger.warning("No video path provided, skipping renaming.")

def match_name(player_in_vid, player_number, logger):
    player = player_in_vid
    player_choices = []
    cleaned_player_in_vid = player_in_vid.lower() # For more accurate matching results
    logger.info(f"{player_number} in video: {player_in_vid}")
    for name in names_list:
        cleaned_name = name.lower() # For more accurate matching results
        fuzz_ratio = fuzz.ratio(cleaned_player_in_vid, cleaned_name)
        fuzz_partial_ratio = fuzz.partial_ratio(cleaned_player_in_vid, cleaned_name)
        
        if cleaned_player_in_vid == cleaned_name:
            logger.info(f"Perfect match: {name}")
            player = name
            return player, 100
        else:
            if fuzz_partial_ratio >= 90:
                logger.info(f"Strong fragment match: {name} => {fuzz_partial_ratio}")
                player_choices.append({"name": name, "ratio": fuzz_partial_ratio})

            if fuzz_ratio >= 90:
                logger.info(f"Strong fragment match: {name} => {fuzz_ratio}")
                player_choices.append({"name": name, "ratio": fuzz_ratio})
            elif 90 > fuzz_ratio >= 50:
                logger.info(f"Close typo match: {name} => {fuzz_ratio}")
                player_choices.append({"name": name, "ratio": fuzz_ratio})
            elif fuzz_ratio < 50:
                player = player_number
    player_choices.sort(key=lambda x: x["ratio"], reverse=True)
    if player_choices:
        player = player_choices[0]['name']
        logger.info(f"From (multiple) close typo matches: {player} => {player_choices[0]['ratio']}")
        return player, player_choices[0]['ratio']
    
    return player_number, 0