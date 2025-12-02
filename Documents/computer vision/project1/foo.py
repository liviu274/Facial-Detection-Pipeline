import cv2
import numpy as np
import os

def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def find_outer_board_normalized(image_path, output_dir='output'):
    image = cv2.imread(image_path)
    if image is None:
        print(f"Error: Image not found at {image_path}")
        return

    # Downsize the image to 1/5 of its original size
    image = cv2.resize(image, (0, 0), fx=0.2, fy=0.2)



    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Normalize brightness using histogram equalization on the Y channel
    yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
    yuv[:,:,0] = cv2.equalizeHist(yuv[:,:,0])
    normalized_image = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

    # Convert to HSV color space
    hsv = cv2.cvtColor(normalized_image, cv2.COLOR_BGR2HSV)

    # Define range for green color of the border - tightened to avoid linoleum
    lower_green = np.array([40, 60, 30])
    upper_green = np.array([80, 255, 255])
    mask = cv2.inRange(hsv, lower_green, upper_green)

    # Morphological operations to get a solid outer border
    kernel = np.ones((15,15),np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    
    # Dilate to fill in gaps in the border
    mask = cv2.dilate(mask, kernel, iterations=1)
    
    # Filter out small disconnected regions that are likely false positives (like linoleum)
    # Find all contours and keep only the largest one (the actual board)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        print("No contours found for the border.")
        return
    
    # Keep only the largest contour (the board)
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Create a new mask with only the largest contour
    filtered_mask = np.zeros_like(mask)
    cv2.drawContours(filtered_mask, [largest_contour], -1, 255, -1)
    mask = filtered_mask

    # Get the rotated bounding box of the largest contour
    rect = cv2.minAreaRect(largest_contour)
    box = cv2.boxPoints(rect)
    box = np.intp(box)

    # Order the points in top-left, top-right, bottom-right, bottom-left order
    ordered_box = order_points(box)

    # Get width and height of the bounding box
    (tl, tr, br, bl) = ordered_box
    widthA = np.linalg.norm(br - bl)
    widthB = np.linalg.norm(tr - tl)
    maxWidth = max(int(widthA), int(widthB))

    heightA = np.linalg.norm(tr - br)
    heightB = np.linalg.norm(tl - bl)
    maxHeight = max(int(heightA), int(heightB))

    # Define the destination points for the warped image
    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, maxHeight - 1],
        [0, maxHeight - 1]], dtype="float32")

    # Compute the perspective transform matrix and then apply it
    M = cv2.getPerspectiveTransform(ordered_box.astype(np.float32), dst)
    warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
    
    crop_img = warped
    
    output_path = os.path.join(output_dir, os.path.basename(image_path))
    cv2.imwrite(output_path, crop_img)
    print(f"Saved board to {output_path}")

if _name_ == '_main_':
    input_folder = 'antrenare'
    output_folder = 'output'

    if not os.path.exists(input_folder):
        print(f"Input folder '{input_folder}' does not exist.")
    else:
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        # List all jpg files in the input folder
        image_files = [f for f in os.listdir(input_folder) if f.lower().endswith('.jpg')]
        
        for image_file in image_files:
            image_path = os.path.join(input_folder, image_file)
            
            print(f"Processing {image_file}...")
            find_outer_board_normalized(image_path, output_folder)