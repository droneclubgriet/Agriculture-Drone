import cv2
import numpy as np
import time
import os

# ============================================================
# PHONE CAMERA STREAM
# ============================================================

PHONE_IP = "192.168.43.1"   # CHANGE THIS to your phone IP
PHONE_PORT = "8080"

# IP Webcam MJPEG stream
CAMERA_URL = f"http://{PHONE_IP}:{PHONE_PORT}/video"

# ============================================================
# SETTINGS
# ============================================================

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

MIN_PATCH_AREA = 150

LOWER_YELLOW = np.array(
    [18, 80, 100],
    dtype=np.uint8
)

UPPER_YELLOW = np.array(
    [35, 255, 255],
    dtype=np.uint8
)

KERNEL = cv2.getStructuringElement(
    cv2.MORPH_RECT,
    (3, 3)
)

# ============================================================
# OUTPUT
# ============================================================

OUTPUT_DIR = "drone_output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

timestamp = time.strftime("%Y%m%d_%H%M%S")

video_filename = os.path.join(
    OUTPUT_DIR,
    f"phone_detection_{timestamp}.mp4"
)

# ============================================================
# CONNECT CAMERA
# ============================================================

print("--------------------------------------------")
print("CONNECTING TO PHONE CAMERA")
print("--------------------------------------------")

print("Stream:", CAMERA_URL)

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():
    print("")
    print("ERROR: Cannot connect to phone camera.")
    print("")
    print("Check:")
    print("1. Phone and laptop are on same network")
    print("2. IP Webcam server is running")
    print("3. PHONE_IP is correct")
    print("4. Open the camera URL in Chrome first")
    exit()

print("Phone camera connected.")

# ============================================================
# VIDEO WRITER
# ============================================================

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

out = cv2.VideoWriter(
    video_filename,
    fourcc,
    CAMERA_FPS,
    (CAMERA_WIDTH, CAMERA_HEIGHT)
)

if not out.isOpened():
    print("ERROR: VideoWriter failed.")
    cap.release()
    exit()

# ============================================================
# FPS
# ============================================================

fps_counter = 0
fps_start = time.time()
display_fps = 0.0

recording_start = time.time()

print("")
print("============================================")
print("PHONE CAMERA YELLOW PATCH DETECTOR")
print("============================================")
print("Resolution : 640 x 480")
print("FPS        : 30")
print("")
print("Yellow HSV:")
print("H: 18 - 35")
print("S: 80 - 255")
print("V: 100 - 255")
print("")
print("Video:")
print(video_filename)
print("")
print("Q = Quit")
print("ESC = Quit")
print("M = Yellow mask")
print("============================================")
print("")

show_mask = False

# ============================================================
# MAIN LOOP
# ============================================================

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Camera frame unavailable.")
            break

        # Resize
        frame = cv2.resize(
            frame,
            (CAMERA_WIDTH, CAMERA_HEIGHT)
        )

        # ====================================================
        # HSV
        # ====================================================

        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

        # ====================================================
        # YELLOW MASK
        # ====================================================

        mask = cv2.inRange(
            hsv,
            LOWER_YELLOW,
            UPPER_YELLOW
        )

        # ====================================================
        # NOISE REDUCTION
        # ====================================================

        mask = cv2.medianBlur(
            mask,
            3
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            KERNEL
        )

        # ====================================================
        # CONTOURS
        # ====================================================

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        patch_count = 0

        # ====================================================
        # YELLOW PATCH PROCESSING
        # ====================================================

        for cnt in contours:

            area = cv2.contourArea(cnt)

            if area <= MIN_PATCH_AREA:
                continue

            patch_count += 1

            x, y, w, h = cv2.boundingRect(cnt)

            cx = x + w // 2
            cy = y + h // 2

            # Yellow bounding box
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 255),
                3
            )

            # Center
            cv2.circle(
                frame,
                (cx, cy),
                5,
                (0, 0, 255),
                -1
            )

            # Label
            cv2.putText(
                frame,
                f"YELLOW: {int(area)} px",
                (x, max(y - 8, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                2
            )

        # ====================================================
        # FPS
        # ====================================================

        fps_counter += 1

        now = time.time()

        elapsed = now - fps_start

        if elapsed >= 1.0:

            display_fps = fps_counter / elapsed

            fps_counter = 0

            fps_start = now

        # ====================================================
        # RECORDING TIMER
        # ====================================================

        recording_seconds = int(
            time.time() - recording_start
        )

        minutes = recording_seconds // 60
        seconds = recording_seconds % 60

        # ====================================================
        # TOP OSD
        # ====================================================

        cv2.rectangle(
            frame,
            (0, 0),
            (CAMERA_WIDTH, 100),
            (0, 0, 0),
            -1
        )

        # REC
        cv2.circle(
            frame,
            (18, 20),
            7,
            (0, 0, 255),
            -1
        )

        cv2.putText(
            frame,
            f"REC {minutes:02d}:{seconds:02d}",
            (32, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        # FPS
        cv2.putText(
            frame,
            f"FPS: {display_fps:.1f}",
            (535, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 255, 255),
            1
        )

        # Detection status
        if patch_count > 0:

            cv2.putText(
                frame,
                f"YELLOW PATCHES: {patch_count}",
                (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2
            )

        else:

            cv2.putText(
                frame,
                "NO YELLOW PATCH",
                (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

        # Camera source
        cv2.putText(
            frame,
            "SOURCE: PHONE CAMERA",
            (10, 82),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1
        )

        # ====================================================
        # RECORD
        # ====================================================

        out.write(frame)

        # ====================================================
        # LIVE WINDOW
        # ====================================================

        cv2.imshow(
            "DRONE CAMERA - YELLOW DETECTION",
            frame
        )

        if show_mask:

            cv2.imshow(
                "YELLOW MASK",
                mask
            )

        # ====================================================
        # KEYBOARD
        # ====================================================

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):

            break

        elif key == 27:

            break

        elif key == ord("m"):

            show_mask = not show_mask

            if not show_mask:

                try:
                    cv2.destroyWindow("YELLOW MASK")
                except:
                    pass

# ============================================================
# CLEANUP
# ============================================================

except KeyboardInterrupt:

    print("\nStopped by user.")

finally:

    cap.release()

    out.release()

    cv2.destroyAllWindows()

print("")
print("--------------------------------------------")
print("COMPLETE")
print("--------------------------------------------")

print("Video saved:")
print(video_filename)