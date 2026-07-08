import cv2
import os
import numpy as np
from color_detector_util import get_limits

img_file = f'{os.path.dirname(__file__)}/output/1-Lushies_2.jpg'
# img_file = f'{os.path.dirname(__file__)}/output/heart.png'
# img_file = f'{os.path.dirname(__file__)}/output/CookiesnCream-player2_1_p1_ocr.jpg'
img = cv2.imread(img_file)
red = [0, 0, 255]
local_output = f"{os.path.dirname(__file__)}/output"
output_file = os.path.join(local_output, f"{os.path.splitext(os.path.basename(img_file))[0]}")


hsv_image = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
lower_limit, upper_limit = get_limits(red)
mask = cv2.inRange(hsv_image, lower_limit, upper_limit)

cv2.imshow("Mask", mask)
# cv2.imshow("HSV", hsv_image)
kernel = np.ones((5, 5), np.uint8)
dilated_mask = cv2.dilate(mask, kernel, iterations=2)
# cv2.imshow("Dilated Mask", dilated_mask)
# contours, _ = cv2.findContours(dilated_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
for contour in contours:
    x, y, w, h = cv2.boundingRect(contour)
    if w > 20 and h > 30: # Adjust these minimum pixel sizes based on your image scale
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
# cv2.imshow("Detected Red Areas", img)
# cv2.imwrite(f"{output_file}_detected_red.jpg", img)
# cv2.imwrite(f"{output_file}_mask.jpg", mask)
cv2.waitKey(0)
cv2.destroyAllWindows()
