import cv2
import numpy as np
import time

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Could not access the camera. Try using index 1 or 2.")
    exit()

# Get frame width & height for saving video
frame_width = int(cap.get(3))
frame_height = int(cap.get(4))

# Video writer (saves output)
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('invisibility_multi.avi', fourcc, 20.0, (frame_width, frame_height))

time.sleep(2)

# Capture background
print("📸 Capturing background... please stay still")
for i in range(60):
    ret, bg = cap.read()
    if ret:
        bg = cv2.flip(bg, 1)
print("✅ Background captured")

# Default cloak color
cloak_color = "red"

print("🎨 Controls → Press 'r'=Red, 'u'=Blue, 'p'=Pink, 'b'=Recapture Background, 'ESC'=Exit")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # 🎨 Select cloak color range
    if cloak_color == "red":
        lower1 = np.array([0, 100, 50])
        upper1 = np.array([10, 255, 255])
        lower2 = np.array([170, 100, 50])
        upper2 = np.array([180, 255, 255])
        mask1 = cv2.inRange(hsv, lower1, upper1)
        mask2 = cv2.inRange(hsv, lower2, upper2)
        mask = mask1 + mask2

    elif cloak_color == "blue":
        lower_blue = np.array([94, 80, 2])
        upper_blue = np.array([126, 255, 255])
        mask = cv2.inRange(hsv, lower_blue, upper_blue)

    elif cloak_color == "pink":
        lower_pink = np.array([140, 100, 100])
        upper_pink = np.array([170, 255, 255])
        mask = cv2.inRange(hsv, lower_pink, upper_pink)

    # Clean mask
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=2)
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
    mask_inv = cv2.bitwise_not(mask)

    # Apply effect
    cloak_area = cv2.bitwise_and(bg, bg, mask=mask)
    non_cloak_area = cv2.bitwise_and(frame, frame, mask=mask_inv)
    final = cv2.addWeighted(cloak_area, 1, non_cloak_area, 1, 0)

    # Show window with current cloak color
    cv2.putText(final, f"Cloak: {cloak_color.upper()}", (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3, cv2.LINE_AA)

    cv2.imshow("🪄 Invisibility Cloak", final)

    # Save
    out.write(final)

    # Keyboard controls
    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC
        break
    elif key == ord('b'):  # recapture background
        print("♻️ Re-capturing background...")
        for i in range(60):
            ret, bg = cap.read()
            if ret:
                bg = cv2.flip(bg, 1)
        print("✅ Background updated")
    elif key == ord('r'):
        cloak_color = "red"
        print("🎨 Cloak color set to RED")
    elif key == ord('p'):
        cloak_color = "pink"
        print("🎨 Cloak color set to PINK")
    elif key == ord('u'):
        cloak_color = "blue"
        print("🎨 Cloak color set to BLUE")

cap.release()
out.release()
cv2.destroyAllWindows()
