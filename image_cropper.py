import cv2
import os

img = cv2.imread(f'{os.path.dirname(__file__)}/output/1 Img 0130_p1.jpg')
img_rsz = cv2.resize(img, (540, 960))
# Let user select ROI (drag a box)
roi = cv2.selectROI("Select ROI", img_rsz, False )
 
# Extract cropped region
# cropped_img = img[int(roi[1]):int(roi[1]+roi[3]), int(roi[0]):int(roi[0]+roi[2])]
cropped_img = img[590:1080, 0:1920]
# y_start: 590, y_end: 1080, x_start: 0, x_end: 1920
print(f"y_start: {int(roi[1])}, y_end: {int(roi[1]+roi[3])}, x_start: {int(roi[0])}, x_end: {int(roi[0]+roi[2])}")
# Save and display cropped image
cv2.imwrite("Cropped.png", cropped_img)
cv2.imshow("Original Image", img)
cv2.imshow("Cropped Image", cropped_img)
cv2.waitKey(0)
cv2.destroyAllWindows()