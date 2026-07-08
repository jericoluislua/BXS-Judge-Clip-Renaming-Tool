import difflib
import jellyfish
import os
from thefuzz import fuzz, process

# file = open(f'{os.path.dirname(__file__)}/names_list.txt', 'r')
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
print(f"Selected: {names_list_files[choice-1]}")


name_replacement_pairs = [(" ", "_"), ("\n", ""), (".", ""), ("&", "n"), ("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Å«", "u"), ("#", "_"), ("Ã¤", "ae")]
names_list = []
with open(f'{selected_names_list_file}', 'r') as selected_names_list_file:
    for name in selected_names_list_file:
        for to_replace, replacement in name_replacement_pairs:
            name = name.replace(to_replace, replacement)
        names_list.append(name)
    selected_names_list_file.close()

# name_in_vid = " Grallodwig"
# name_in_vid = " ydwig"
# name_in_vid = " biter"
# name_in_vid = "laffian"
# name_in_vid = "Reunion"
# name_in_vid = "KReunion"
# name_in_vid = "LD6O"
# name_in_vid = "LDGO"
# name_in_vid = "LOGQ"
# name_in_vid = "ing Summons"
# name_in_vid = "Summons"
# name_in_vid = "Mikes"
# name_in_vid = "Blader Ben"
name_in_vid = "saku naitr"

cleaned_name_in_vid = name_in_vid.lower()
for to_replace, replacement in name_replacement_pairs:
    cleaned_name_in_vid = cleaned_name_in_vid.replace(to_replace, replacement)
print("Player in video:", name_in_vid)
player_choices = []
for name in names_list:
    cleaned_name = name.lower()
    fuzz_ratio = fuzz.ratio(cleaned_name_in_vid, cleaned_name)
    fuzz_partial_ratio = fuzz.partial_ratio(cleaned_name_in_vid, cleaned_name)
    if cleaned_name_in_vid == cleaned_name:
        print("Perfect match:", name)
        player = name
        break
    else:
        if fuzz_partial_ratio >= 90: 
            print(f"Strong Partial Fragment Match: {name}, {fuzz_partial_ratio}")
            player_choices.append({"name": name, "ratio": fuzz_partial_ratio})

        if fuzz_ratio >= 90:
            print(f"Strong Fragment Match: {name}, {fuzz_ratio}")
            player_choices.append({"name": name, "ratio": fuzz_ratio})
        elif 90 > fuzz_ratio >= 50:
            print(f"Close Typo Match: {name}, {fuzz_ratio}")
            player_choices.append({"name": name, "ratio": fuzz_ratio})
        player_choices.sort(key=lambda x: x["ratio"], reverse=True)
player = player_choices[0]['name']
print("Chosen player:", player)