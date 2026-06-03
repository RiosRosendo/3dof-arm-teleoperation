# 3-DOF Arm Teleoperation via Body Pose

## Project Overview

3-DOF robotic arm teleoperation system controlled exclusively through body pose detection and hand gestures. Uses MediaPipe for real-time human pose estimation and hand tracking, Processing for 3D visualization, and serial communication for arm control.

### Key Features
- **Body Pose Control**: Real-time detection of shoulder, elbow, and wrist angles
- **Hand Gesture Recognition**: Open/closed hand detection for claw control
- **Head Tilt Integration**: Head rotation for arm base rotation
- **Real-time Visualization**: 3D arm simulation in Processing
- **Camera-based Interface**: No special equipment needed—just a webcam
- **Zero-latency Control**: Direct body-to-robot mapping

---

## Performance Metrics
| Metric | Value |
|--------|-------|
| Pose Detection FPS | 30 Hz |
| Detection Confidence | 0.5+ |
| DOF (Degrees of Freedom) | 3 (shoulder, elbow, wrist) |
| Gripper States | Open/Closed/Partial |
| Head Tilt Range | ±25° |

---

## Tech Stack

### Computer Vision & AI
- **MediaPipe** (Pose, Face Mesh, Hands)
- **OpenCV** (Camera capture, video processing)
- **Python 3.x**

### Visualization & Simulation
- **Processing 4.x** (Java-based 3D rendering)
- **3D Models** (.obj format)

### Communication
- **Serial Port** (Python ↔ Processing)
- **Data Format**: CSV (angles + hand state)

---

## Prerequisites

### Software
- Python 3.7+
- Processing 4.0+ (download from processing.org)
- OpenCV (`pip install opencv-python`)
- MediaPipe (`pip install mediapipe`)
- NumPy (`pip install numpy`)

### Hardware
- Webcam (any USB webcam, laptop built-in works)
- Processing-compatible 3D graphics (most laptops)

---

## Installation

### Clone Repository
```bash
git clone https://github.com/RiosRosendo/3dof-arm-teleoperation.git
cd 3dof-arm-teleoperation
```

### Install Python Dependencies
```bash
pip install opencv-python mediapipe numpy
```

### Run Pose Detection (Python)
```bash
python pose_detection.py
```

### Run 3D Visualization (Processing)
1. Open `teleop.pde` in Processing
2. Click "Play" or press Ctrl+R
3. A window with 3D arm visualization opens
4. Position webcam in front of you
5. Start moving—the arm responds to your body!

---

## Architecture

```
Webcam Input
    ↓
MediaPipe Pose Detection
├─ Right Arm (Shoulder → Elbow → Wrist angles)
├─ Head Position (Tilt angle)
└─ Right Hand (Open/Close state)
    ↓
Angle Calculations & Smoothing
    ↓
Write to arm_angles.txt
    ↓
Processing Application
    ├─ Read arm_angles.txt
    ├─ Update 3D arm model
    └─ Render & Display visualization
```

---

## Control Mapping

### Arm Movement
| Body Control | Arm Response |
|--------------|--------------|
| Raise right arm | Shoulder moves up |
| Lower right arm | Shoulder moves down |
| Bend elbow | Elbow angle decreases |
| Extend arm | Elbow angle increases |
| Point finger up/down | Wrist rotates |

### Gripper Control
| Hand State | Gripper |
|------------|---------|
| Open hand | Gripper open (0°) |
| Closed fist | Gripper closed (90°) |
| Partial | Intermediate positions |

### Base Rotation
| Head Movement | Rotation |
|---------------|----------|
| Tilt head left | Rotate CCW |
| Tilt head right | Rotate CW |
| Head level | No rotation |

---

## File Structure

```
3dof-arm-teleoperation/
├── pose_detection.py          # Main Python pose detection engine
├── teleop.pde                 # Processing main sketch
├── brazo/
│   ├── brazo.pde             # Arm 3D model logic
│   └── arm_angles.txt         # Real-time angle data (auto-generated)
├── data/
│   ├── r1.obj                # Link 1 (shoulder)
│   ├── r2.obj                # Link 2 (elbow)
│   ├── r3.obj                # Link 3 (wrist)
│   └── r4.obj                # End effector/gripper
├── docs/
│   └── 3DOF_Teleoperation_Report.pdf
└── README.md
```

---

## Usage

### Step 1: Start Python Pose Detection
```bash
python pose_detection.py
```

You'll see:
- OpenCV window showing your webcam feed
- Real-time shoulder, elbow, wrist angles
- Hand open/closed state
- Head tilt angle
- Control instructions on-screen

### Step 2: Open Processing Visualization
1. Launch Processing
2. Open `teleop.pde`
3. Click Play (▶)
4. A window opens with 3D arm model

### Step 3: Control the Arm
1. Position webcam where it can see your upper body
2. Move your right arm—3D arm follows
3. Open/close right hand—gripper responds
4. Tilt head—base rotates

### Troubleshooting
- **No camera detected**: Try camera index 0 or 1 (code will prompt)
- **Angles jumping**: Increase `min_tracking_confidence` in code
- **Processing not updating**: Check `arm_angles.txt` is in `brazo/` folder
- **Laggy response**: Lower camera resolution or reduce Processing sketch complexity

---

## Demo Video
📹 [Watch teleoperation in action](https://youtu.be/rwZ0-BKw0KM)

---

## Technical Details

### MediaPipe Integration
- Pose estimation: 33 body landmarks
- Face mesh: 468 facial landmarks (head tilt)
- Hands: 21 hand landmarks per hand

### Angle Calculations
- Shoulder: angle between hip → shoulder → elbow
- Elbow: angle between shoulder → elbow → wrist
- Wrist: finger pointing direction relative to wrist
- Head: eye line tilt angle

### Data Format (arm_angles.txt)
```
shoulder_angle,elbow_angle,wrist_angle,head_tilt,claw_state,hand_state
90.5,85.3,120.0,-5.2,0.75,OPEN
```

---

## References
- [MediaPipe Pose Documentation](https://google.github.io/mediapipe/solutions/pose)
- [MediaPipe Hands](https://google.github.io/mediapipe/solutions/hands)
- [Processing Official Guide](https://processing.org/tutorials)
- [OpenCV Python Tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html)

---

## License
MIT License - See LICENSE file for details

---

## Contributors
**Rosendo De Los Rios Moreno** - Full implementation

---

## Contact
📧 Email: delosriosrosendo@gmail.com  
🔗 GitHub: [@RiosRosendo](https://github.com/RiosRosendo)  
🔗 LinkedIn: [delosriosrosendo](https://linkedin.com/in/delosriosrosendo)
