import os
import cv2

video_file = '' # Put in path to video file here C:/path/video.mp4

vid = cv2.VideoCapture(video_file)
chosen_frame = int(vid.get(cv2.CAP_PROP_FRAME_COUNT) * 0.75)
frame_to_process = None
local_output = f"./judge-clip-renamer/output"
parent_dir_basename = ''
sub_dir_basename = ''
print('sub', os.path.basename(os.path.dirname(video_file)))
print('parent', os.path.basename(os.path.dirname(os.path.dirname(video_file))))
nametag_choice = input("Side nametag (1) or front nametag (2), 'c','q' or 'Esc' key to cancel: ")
if nametag_choice == 'c' or nametag_choice == 'q' or nametag_choice == '\x1b':  # '\x1b' is the Escape key
    exit()


while chosen_frame >= 0:
    vid.set(cv2.CAP_PROP_POS_FRAMES, chosen_frame)
    success, frame = vid.read()
    # cv2.imshow("Output", frame)
    if success:
        frame_to_process = frame.copy()
        vid.release() 
        break
    else:
        chosen_frame -= 50
        if chosen_frame < 0:  
            print("No frames could be read from the video.")
            vid.release()
            break
        print(f"Failed to grab frame. Lowering frame number. Current frame: {chosen_frame}")


if frame_to_process is not None:
    # old side nametag processing
    dir_basename = os.path.basename(video_file)
    local_output = f"{os.path.dirname(__file__)}/output"
    output_file = os.path.join(local_output, f"{os.path.splitext(os.path.basename(video_file))[0]}")
    height, width = frame_to_process.shape[:2]
    if nametag_choice == '1':
        p1_x1, p1_x2 = int(width*0), int(width*0.4) # Player 1 width
        p2_x1, p2_x2 = int(width*0.7), int(width*1.0) # Player 2 width
        y1, y2 = int(height*0), int(height*1.0) # Player 1 & 2 height

        cropped_frame_p1 = frame_to_process[y1:y2, p1_x1:p1_x2]
        cropped_frame_p2 = frame_to_process[y1:y2, p2_x1:p2_x2]
        
        rotated_neg_ninety = cv2.rotate(cropped_frame_p1, cv2.ROTATE_90_COUNTERCLOCKWISE)
        rotated_ninety = cv2.rotate(cropped_frame_p2, cv2.ROTATE_90_CLOCKWISE)

        cv2.imwrite(f"{output_file}_p1.jpg", rotated_neg_ninety)
        cv2.imwrite(f"{output_file}_p2.jpg", rotated_ninety)

    # new front nametag processing
    elif nametag_choice == '2':
        height, width = frame_to_process.shape[:2]
        x1, x2 = int(width*0.0), int(width*1.0)
        y1, y2 = int(height*0.55), int(height*1.0)
        cropped_frame = frame_to_process[y1:y2, x1:x2]
        cv2.imwrite(f"{output_file}.jpg", cropped_frame)
        # cv2.imwrite(f"{output_file}.jpg", frame_to_process)
        print("done")