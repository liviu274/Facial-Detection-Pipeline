def extrage_careu(image):
    
    # Unprocessed image size is 3072 x 4080
    # we'll resize it to 1/3 scale
    new_width = int(3072 // 6)
    new_height = int(4080 // 6)
    image = cv.resize(image, (new_width, new_height))
    # show_image('image', image)
    
    # crop the cuttom part of the image, to eliminate the table edge
    x_start, y_start, x_end, y_end = 0, 162, 512, 680
    image = image[y_start:y_end, x_start:x_end]
    # show_image('image', image)
    removed_buffer = new_height - (y_end - y_start)
    new_height -= removed_buffer
    
    # rotate slightly counter-clockwise (to the left)
    angle = -1.8  # degrees; positive = counter-clockwise
    center = (new_width // 2, new_height // 2)
    M = cv.getRotationMatrix2D(center, angle, 1.0)
    image = cv.warpAffine(image, M, (new_width, new_height), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
    formatted_preprocessed_image = image.copy
    # show_image('image', image)
    # Switch to hsv and create a mask to highlight the dark green edges
    hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
    
    # create mask
    mask1 = cv.inRange(hsv, (40,60,30), (80,255,255))  
    # mask_combined = mask1 + mask2
    # BACKUPS:
    # mask1 = cv.inRange(hsv, (30,60,80), (180,255,255))
    # mask2 = cv.inRange(hsv, (85,255,255), (180,255,255))
    
    # mask1 = cv.inRange(hsv, (35,80,80), (180,255,255))
    # mask2 = cv.inRange(hsv, (85,255,255), (180,255,255
    
    # mask1 = cv.inRange(hsv, (17,37,61), (180,255,255))
    # mask1 = cv.inRange(hsv, (17,35,26), (180,255,255))
    
    
    # optional: clean small holes / noise in the mask
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (15,15))
    mask1 = cv.morphologyEx(mask1, cv.MORPH_CLOSE, kernel)
    mask1 = cv.dilate(mask1, kernel, iterations=1)
    # show_image('mask', mask1)
    # # apply mask (result replaces `image` as expected by the following code)
    # image = cv.bitwise_and(image, image, mask=mask1)
    # show_image('masked_image', image)
    # # Switch to grayscale for edge detection
    # image = cv.cvtColor(image,cv.COLOR_BGR2GRAY)
    # # Reduce noise with median blur (good for salt-and-pepper) then Gaussian blur
    # image_m_blur = cv.medianBlur(image,3)
    # image_g_blur = cv.GaussianBlur(image_m_blur, (0, 0), 5) 
    # # Sharpen image by combining median and gaussian blurred versions
    # image_sharpened = cv.addWeighted(image_m_blur, 1.2, image_g_blur, -0.8, 0)
    # # Threshold to obtain a binary image (foreground vs background)
    # # (commented out debug display)
    # # show_image('image_sharpened',image_sharpened)
    # _, thresh = cv.threshold(image_sharpened, 1, 255, cv.THRESH_BINARY)

    # # Erode to remove small artifacts / thin lines
    # kernel = np.ones((3, 3), np.uint8)
    # thresh = cv.erode(thresh, kernel)
    # # show_image('image_thresholded',thresh)

    # # Edge detection to find contours of the puzzle
    # edges =  cv.Canny(image_sharpened ,150,500)
    # show_image('edges',edges)
    contours, _ = cv.findContours(mask1,  cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    if not contours:
        print("No contours found")
        return
    
    board_contour = max(contours, key=cv.contourArea)
    pts = board_contour.squeeze()
    if pts.ndim == 1:
        pts = np.array([pts])

    # Use sum (x+y) to get TL (min) and BR (max)
    sums = pts.sum(axis=1)
    top_left = tuple(pts[np.argmin(sums)].astype(int))
    bottom_right = tuple(pts[np.argmax(sums)].astype(int))

    # Use diff (y-x) to get TR (min y-x => max x-y) and BL (max y-x => min x-y)
    diff = np.diff(pts, axis=1).squeeze()
    top_right = tuple(pts[np.argmin(diff)].astype(int))
    bottom_left = tuple(pts[np.argmax(diff)].astype(int))
    # Variables to track the largest quadrilateral found
    # max_area = 0
   
    # # Iterate over contours to find the one corresponding to the puzzle boundary
    # for i in range(len(contours)):
    #     if(len(contours[i]) >3):
    #         possible_top_left = None
    #         possible_bottom_right = None
    #         # Find the points with minimal and maximal x+y as candidates for TL and BR
    #         for point in contours[i].squeeze():
    #             if possible_top_left is None or point[0] + point[1] < possible_top_left[0] + possible_top_left[1]:
    #                 possible_top_left = point

    #             if possible_bottom_right is None or point[0] + point[1] > possible_bottom_right[0] + possible_bottom_right[1] :
    #                 possible_bottom_right = point

    #         # Use difference (x-y) to pick TR (min) and BL (max) from contour points
    #         diff = np.diff(contours[i].squeeze(), axis = 1)
    #         possible_top_right = contours[i].squeeze()[np.argmin(diff)]
    #         possible_bottom_left = contours[i].squeeze()[np.argmax(diff)]

    #         # Compute area of the quadrilateral formed by these four corner candidates
    #         quad = np.array([[possible_top_left],[possible_top_right],[possible_bottom_right],[possible_bottom_left]])
    #         area = cv.contourArea(quad)
    #         # Keep the largest quadrilateral (assumed to be the puzzle)
    #         if area > max_area:
    #             max_area = area
    #             top_left = possible_top_left
    #             bottom_right = possible_bottom_right
    #             top_right = possible_top_right
    #             bottom_left = possible_bottom_left

    # # Cell size is 60px
    
    # if max_area == 0:
    #     print("Could not determine an area")
    #     return
    
    # Optional: draw detected corners for debug visualization
    # ensure we have a 3-channel BGR image for drawing colored markers
    if image.ndim == 2 or (image.ndim == 3 and image.shape[2] == 1):
        image_copy = cv.cvtColor(image.copy(), cv.COLOR_GRAY2BGR)
    else:
        image_copy = image.copy()
    cv.circle(image_copy,tuple(top_left),20,(0,0,255),-1)
    cv.circle(image_copy,tuple(top_right),20,(0,0,255),-1)
    cv.circle(image_copy,tuple(bottom_left),20,(0,0,255),-1)
    cv.circle(image_copy,tuple(bottom_right),20,(0,0,255),-1)
    show_image("detected corners",image_copy)
    
    # Call it to get the actual image array before slicing.
    result = formatted_preprocessed_image()[top_left[1]:bottom_right[1], top_left[0]:bottom_right[0]]
    if result.size == 0:
        print("Extracted result has zero size — cannot resize. Check corner detection.")
    else:
        result = cv.resize(result, (960, 960), interpolation=cv.INTER_AREA)
        # show_image('result', result)
    return result
    # # Prepare source and destination points for perspective transform
    # puzzle = np.array([top_left,top_right,bottom_right,bottom_left], dtype = "float32")
    # destination_of_puzzle = np.array([[0,0],[width,0],[width,height],[0,height]], dtype = "float32")

    # # Compute homography and warp the image to get a top-down view of the puzzle
    # M = cv.getPerspectiveTransform(puzzle,destination_of_puzzle)
    # result = cv.warpPerspective(image, destination_of_puzzle, (width, height))
    # # Convert back to BGR because downstream code expects a 3-channel image
    # result = cv.cvtColor(result,cv.COLOR_GRAY2BGR)
    
    # return result