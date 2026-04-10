# ✋ Hand Gesture Control for Windows

Control your Windows laptop using just your webcam and hand gestures — no extra hardware needed. Built with MediaPipe, OpenCV, and Python.
---

## 🎮 Gestures & Controls

| Gesture | Hand | Action |
|---|---|---|
| 🖐 Open palm | Either | Minimize window |
| ✊ Fist | Either | Maximize window |
| ☝ Index finger only | Right | Next Chrome tab |
| ✌ Peace sign | Right | Previous Chrome tab |
| ☝ Index finger only | Left | Switch window (Alt+Tab) |
| 👌 Pinch (open/close) | Either | Volume control |

---

## 🛠️ Tech Stack

- **[MediaPipe](https://mediapipe.dev/)** — Hand landmark detection (21 points per hand)
- **[OpenCV](https://opencv.org/)** — Webcam feed processing
- **[PyAutoGUI](https://pyautogui.readthedocs.io/)** — Keyboard shortcut simulation
- **[pycaw](https://github.com/AndreMiras/pycaw)** — Windows audio volume control
- **[NumPy](https://numpy.org/)** — Pinch distance calculations

---

## ⚙️ Setup & Installation

### Prerequisites
- Windows 10 or 11
- Python 3.11 ([download here](https://www.python.org/downloads/release/python-3119/))
- A working webcam
- VS Code (recommended)

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/Hand_GestureControl.git
cd Hand_GestureControl
```

**2. Create a virtual environment**
```bash
C:\Users\YOUR_USERNAME\AppData\Local\Programs\Python\Python311\python.exe -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install mediapipe==0.10.9 opencv-python pyautogui pycaw comtypes numpy
```

**4. Run the project**
```bash
python gesture_control.py
```

Press **Q** to quit the camera window.

---

## 📁 Project Structure

```
Hand_GestureControl/
│
├── gesture_control.py    # Main script
├── debug_gestures.py     # Debug tool to test gesture readings
├── requirements.txt      # Python dependencies
└── README.md
```

---

## 💡 How It Works

1. OpenCV captures your webcam feed frame by frame
2. MediaPipe detects your hand and returns 21 landmark coordinates
3. The script checks which fingers are up/down based on landmark positions
4. A pinch is detected separately using the distance between thumb and index fingertips
5. Each recognized gesture triggers a system action via PyAutoGUI or pycaw
6. A 1.5 second cooldown prevents accidental repeated triggers

---

## 🔧 Customization

To add a new gesture, open `gesture_control.py` and add an `elif` block inside `perform_action`:

```python
# Example: pinky only → open Task Manager
elif fingers == [0, 0, 0, 0, 1]:
    pyautogui.hotkey('ctrl', 'shift', 'esc')
    gesture_label = "Task Manager"
    last_action_time = now
```

To find what pattern a gesture produces, run the debug script:
```bash
python debug_gestures.py
```
It prints the finger pattern live so you can map any hand pose to any action.

---

## ⚠️ Known Limitations

- Thumb detection is mirrored for the left hand (this is accounted for in the code)
- Works best in good lighting — avoid strong backlight behind your hand
- Designed for one hand at a time (`max_num_hands=1`)

---

## 📄 License

MIT License — free to use and modify.

---

## 🙏 Acknowledgements

- [Google MediaPipe](https://github.com/google/mediapipe) for the hand tracking model
- [pycaw](https://github.com/AndreMiras/pycaw) for Windows audio control