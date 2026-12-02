# Agriculture Drone – Yellow Patch Detection

Agriculture drone project by the **Drone Club, GRIET** (Gokaraju Rangaraju Institute of Engineering and Technology), presented at the Project Expo at **Geetanjali College of Engineering and Technology** (organized by the IEEE Industrial Electronics Society with the Department of EEE).

🏆 **3rd Prize – Project Expo**

![Brochure](docs/brochure.jpeg)

## Focus Areas

- Crop health monitoring
- Automatic crop scouting
- Yellow patch detection
- Smart sensor integration
- Sustainable farming technology

## Yellow Patch Detector

`src/phone_yellow_detector.py` reads a live video stream from a phone camera (IP Webcam app, MJPEG) and detects yellow patches using OpenCV:

1. Converts each frame to HSV and masks yellow (H 18–35, S 80–255, V 100–255).
2. Cleans the mask with a median blur and morphological opening.
3. Finds contours larger than 150 px and draws a bounding box, center point, and area label for each.
4. Shows an on-screen overlay (REC timer, FPS, patch count) and records the annotated video to `drone_output/`.

### Requirements

- Python 3
- A phone running the IP Webcam app, on the same network as the computer

```bash
pip install -r requirements.txt
```

### Usage

Set `PHONE_IP` (and `PHONE_PORT` if needed) at the top of the script, then run:

```bash
python src/phone_yellow_detector.py
```

| Key       | Action                  |
|-----------|-------------------------|
| `Q` / `Esc` | Quit                  |
| `M`       | Toggle yellow mask view |

Recordings are saved as `drone_output/phone_detection_<timestamp>.mp4`.

## Project Structure

```
.
├── docs/
│   └── brochure.jpeg
├── src/
│   └── phone_yellow_detector.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Team – Drone Club, GRIET

- G. Sahasra
- N. Bhargavi
- G. Akhil Raguram
- K. Sai Rohan
