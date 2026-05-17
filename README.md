# 🔍 Spycam Detection System

A Python-based security tool that detects suspicious hidden cameras in your environment using computer vision (YOLOv8), network scanning, and OpenCV — with a web interface for monitoring and reports.

---

## 📌 Overview

Hidden cameras in public spaces, hotel rooms, and offices are a growing privacy concern. This system scans both your **local camera feed** (for suspicious lens brightness patterns) and your **network** (for unknown connected devices) to help identify potential spy cameras and flag them for review.

---

## ✨ Features

- 📷 **Camera detection** — Uses OpenCV to detect abnormal brightness patterns associated with spy camera lenses
- 🌐 **Network scanning** — Scans the local network using ARP to identify suspicious/unknown connected devices
- 🤖 **YOLOv8 integration** — Object detection model (`yolov8n.pt`) for visual identification
- 🗄️ **Database logging** — Stores all detections in a SQLite database (`spycam.db`)
- 📸 **Suspicious frame capture** — Automatically saves screenshots of suspicious detections as timestamped images
- 📊 **Detection report** — Generates a text summary report (`spycam_report.txt`) with total detections
- 🌍 **Web interface** — Frontend with HTML/CSS/JS for viewing detection results
- ⚙️ **Risk engine** — Scores and ranks detected threats by risk level

---

## 🛠️ Tech Stack

| Technology | Usage |
|---|---|
| Python 3.x | Core language |
| OpenCV (`cv2`) | Camera feed processing & brightness detection |
| YOLOv8 (Ultralytics) | Object detection model |
| SQLite | Local database for detection logs |
| Flask (Web UI) | Serving the frontend interface |
| HTML / CSS / JavaScript | Frontend dashboard |
| ARP / subprocess | Local network scanning |

---

## 📁 Project Structure

```
spycam_detection_system/
│
├── detector/
│   ├── detection.py        # OpenCV camera brightness detection
│   ├── network_scan.py     # ARP-based local network scanner
│   └── risk_engine.py      # Threat scoring and risk assessment
│
├── static/
│   ├── style.css           # Web UI styles
│   └── main.js             # Web UI logic
│
├── spycam.db               # SQLite detection database
├── detection.json          # Detection results in JSON format
├── spycam_report.txt       # Summary report (81 detections logged)
├── yolov8n.pt              # YOLOv8 nano model weights
├── requirements.txt        # Python dependencies
├── Presentation.pptx       # Project presentation
└── README.md
```

---

## 🚀 How to Run

**1. Clone the repository**
```bash
git clone https://github.com/Jaykumartirgar/spycam-detection-system.git
cd spycam-detection-system
```

**2. Install dependencies**
```bash
pip install opencv-python ultralytics flask
```

**3. Run the detector**
```bash
python detector/detection.py
```

**4. View the web interface**
```bash
# If Flask app entry point is available:
python app.py
# Then open http://localhost:5000 in your browser
```

---

## 🧠 How It Works

### Camera Detection
1. Opens the default camera using `cv2.VideoCapture(0)`
2. Captures a frame and converts it to grayscale
3. Applies brightness threshold — spy camera lenses often emit a bright infrared dot
4. If bright spot area exceeds threshold → flags as suspicious
5. Saves the frame as a timestamped `.jpg` file

### Network Scanning
1. Runs the system's `arp -a` command to list all devices on the LAN
2. Counts "dynamic" entries — unknown/new devices on the network
3. Returns a suspicion count for further risk scoring

### Risk Engine
- Combines camera and network signals
- Assigns a risk score to each detection event
- Logs results to SQLite database and JSON file

---

## 📊 Sample Output

```
Total Detections: 81
Suspicious frames saved: suspicious_094759.jpg, suspicious_094806.jpg ...
Report: spycam_report.txt
```

---

## ⚠️ Disclaimer

This tool is built for **educational and personal privacy protection purposes only**. Use it responsibly and only on networks and environments you own or have permission to scan.

---

## 📸 Screenshots

> *(Add screenshots of the web dashboard and detection output here)*

---

## 🙋 Author

**Jaykumar Tirgar**
- GitHub: [@Jaykumartirgar](https://github.com/Jaykumartirgar)
- LinkedIn: [jay-tirgar](https://www.linkedin.com/in/jay-tirgar-05b359349/)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
