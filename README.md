# AI-LANG_LEARN-PTZ-AI-Operator

Real-time AI-powered PTZ camera control system built with LangChain, Computer Vision, and PTZOptics HTTP-CGI integration.

---

## 🚀 Overview

AI-LANG_LEARN-PTZ-AI-Operator is an intelligent agent that controls a PTZOptics camera using natural language commands.

The system integrates:

- 🎥 PTZOptics HTTP-CGI control API
- 👁 Real-time computer vision (YOLOv8 person detection)
- 🧠 LangChain tool-calling agent
- 🔁 Closed-loop auto-centering control logic

The result is a perception → reasoning → action pipeline that allows an LLM to orchestrate physical camera movement safely and deterministically.

---

## ✨ Key Features

- Natural language PTZ control
- Auto-detect and center a person in frame
- Dynamic zoom control based on subject size
- Preset recall and motion nudging
- Tool-based AI agent architecture
- Snapshot-based real-time frame analysis
- Modular and extensible design

---

## 🧠 System Architecture

User Command  
↓  
LangChain Agent  
↓  
Tool Invocation  
↓  
Snapshot Capture (`/snapshot.jpg`)  
↓  
YOLO Person Detection  
↓  
Control Logic (Pan / Tilt / Zoom)  
↓  
Camera Adjustment  
↓  
Repeat Until Centered  

---

## ⚙️ How It Works

### 1️⃣ Perception Layer
The system captures a JPEG snapshot from the PTZOptics camera using:

```
http://<CAMERA_IP>/snapshot.jpg
```

A YOLOv8 model detects people and returns:
- Bounding box coordinates
- Confidence score
- Normalized center position
- Relative bounding box area

---

### 2️⃣ Control Layer (Closed-Loop System)

The algorithm:

- Compares bounding box center to frame center
- Applies a deadband threshold
- Sends small PTZ pulses to avoid overshoot
- Adjusts zoom based on subject size
- Re-samples frame
- Stops once centered

This creates a feedback control loop.

---

### 3️⃣ Reasoning Layer (LangChain Agent)

The LangChain agent:

- Interprets natural language commands
- Calls structured camera tools
- Never directly controls hardware
- Delegates deterministic motion to control functions

Example tools:
- `find_person_and_center()`
- `go_preset(n)`
- `nudge(direction)`
- `zoom_step(direction)`
- `stop_camera()`

---

## 🛠 Tech Stack

- Python 3.11+
- LangChain (Tool-Calling Agent)
- OpenAI (LLM backend)
- Ultralytics YOLOv8
- OpenCV
- Requests
- python-dotenv
- PTZOptics HTTP-CGI API

---

## 📂 Project Structure

```
AI-LANG_LEARN-PTZ-AI-Operator/
│
├── config.py
├── ptzoptics.py
├── vision_yolo.py
├── auto_center.py
├── agent_langchain.py
├── cli.py
├── requirements.txt
└── README.md
```

---

## 🔧 Setup Instructions

### 1️⃣ Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-LANG_LEARN-PTZ-AI-Operator.git
cd AI-LANG_LEARN-PTZ-AI-Operator
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Configure Environment

Create a `.env` file in the root directory:

```
CAMERA_IP=192.168.1.50
CAMERA_USER=admin
CAMERA_PASS=password
OPENAI_API_KEY=your_openai_key
```

---

## ▶️ Running the Application

```bash
python cli.py
```

Example commands:

```
find a person
preset 1
zoom out
stop
```

---

## 📡 PTZOptics Integration

The system uses PTZOptics HTTP-CGI endpoints:

Pan / Tilt / Stop:
```
/cgi-bin/ptzctrl.cgi?ptzcmd&LEFT&panSpeed&tiltSpeed
/cgi-bin/ptzctrl.cgi?ptzcmd&PTZSTOP&1&1
```

Zoom:
```
/cgi-bin/ptzctrl.cgi?ptzcmd&ZOOMIN&speed
```

Preset:
```
/cgi-bin/ptzctrl.cgi?ptzcmd&POSCALL&n
```

Snapshot:
```
/snapshot.jpg
```

No WebRTC dependency is required.

---

## 🔄 Control Logic Summary

| Condition | Action |
|------------|--------|
| No person detected | Sweep search |
| Subject left | Pan left |
| Subject right | Pan right |
| Subject above | Tilt up |
| Subject below | Tilt down |
| Subject too small | Zoom in |
| Subject too large | Zoom out |
| Within deadband | Stop |

---

## 📈 Future Enhancements

- Face tracking mode
- Speaker detection integration
- Web UI (Streamlit dashboard)
- Event timeline storage
- Multi-person tracking
- ONVIF protocol support
- WebRTC live preview panel
- Async processing pipeline

---

## 🎯 Learning Objectives

This project demonstrates:

- LangChain tool-calling agents
- LLM orchestration of physical systems
- Closed-loop control systems
- Real-time perception-to-action pipelines
- Computer vision integration
- Modular robotics architecture

---

## 🧪 Example Use Cases

- Automated lecture tracking
- Smart meeting rooms
- Conference speaker framing
- AI-assisted broadcast setups
- Robotics experimentation

---

## 📜 License

MIT License
