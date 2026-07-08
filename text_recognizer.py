from paddleocr import PaddleOCR
import os
import cv2

# local_output = f"./output"
filepath = r'F:\dev_projects\Python\judge-clip-renamer\output\Judge-clips\Stadium 1\Gaffzgor-Miguel_2_p2.jpg'
vid = cv2.VideoCapture(filepath)
chosen_frame = int(vid.get(cv2.CAP_PROP_FRAME_COUNT) * 0.75)
frame_to_process = None

ocr = PaddleOCR(
text_detection_model_name="PP-OCRv5_server_det", # to test
text_recognition_model_name="PP-OCRv5_server_rec", # to test
use_doc_orientation_classify=False,    
use_doc_unwarping=False,
use_textline_orientation=False,
enable_mkldnn=False,
text_det_unclip_ratio=2.1,
lang="en")

result = ocr.predict(filepath)
for res in result:
        # res.print()
        # res.save_to_img(f"{os.path.dirname(__file__)}/output/{os.path.splitext(os.path.basename(filepath))[0]}_ocr.jpg")
        res.save_to_json(f"{os.path.dirname(__file__)}/output/{os.path.splitext(os.path.basename(filepath))[0]}_ocr.json")

data = result[0]
texts = data.get("rec_texts", [])
coords = data.get("rec_boxes", [])
paired_results = []
for i in range(len(texts)):
        paired_results.append({
                "text": texts[i],
                "x_min": coords[i][0],
                "x_max": coords[i][2],
                "y_max": coords[i][3]
        })
print(paired_results)