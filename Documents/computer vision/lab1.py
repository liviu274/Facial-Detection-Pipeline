import cv2 as cv

image = cv.imread("football.jpg", cv.IMREAD_GRAYSCALE)

cv.imshow("windowName", image)
cv.waitKey(0)
cv.destroyAllWindows()

