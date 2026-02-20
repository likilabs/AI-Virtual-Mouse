# 🖱️ AI Virtual Mouse — Computer Vision

> Control your cursor, click, and scroll using only your hand. No mouse required.

Built with Python, OpenCV, and MediaPipe. Optimized for **Apple Silicon (M1/M2/M3)** with full cross-platform support for Windows and Linux.

---

## ✨ Features

| Gesture | Action |
|---|---|
| ☝️ Point with Index Finger | Move cursor |
| 🤏 Pinch Index + Thumb | Left click |
| ✌️ Peace sign (Index + Middle up) | Enter scroll mode |

- **Smooth Tracking** — Exponential smoothing eliminates jitter for fluid cursor movement
- **Adaptive Active Area** — Maps a smaller on-screen zone to your full monitor, so you never need to stretch your arm
- **Smart State Locking** — Cursor freezes automatically in Scroll Mode to prevent accidental clicks
- **Live HUD** — Real-time overlay showing current mode and click status directly on the video feed

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| `opencv-python` | Real-time webcam capture & rendering |
| `mediapipe` | Google's ML hand landmark detection |
| `pyautogui` | OS-level cursor & click control |
| `numpy` | Coordinate math & mapping |

**Language:** Python 3.9+

---

## 🚀 Setup & Installation

### 1. Clone the repository
```bash
cd ai-virtual-mouse
```

### 2. Create a virtual environment (recommended)
```bash
python3 -m venv venv
source venv/bin/activate       # macOS/Linux
# venv\Scripts\activate        # Windows
```

### 3. Install dependencies
```bash
pip install opencv-python mediapipe==0.10.9 pyautogui numpy
```
> **Note:** `mediapipe==0.10.9` is pinned for maximum stability on macOS Apple Silicon.

---

## 🍎 macOS — Required Accessibility Setup

macOS blocks Python scripts from controlling the mouse by default. You **must** grant Accessibility permissions before running.

1. Open **System Settings → Privacy & Security → Accessibility**
2. Click the **+** button
3. Add **VS Code** (or whichever Terminal/IDE you use to run the script)

> **Troubleshooting:** If the script runs but the cursor doesn't move, select your app in the Accessibility list → click **−** to remove it → re-add it. This forces macOS to reset the permission.

---

## 🎮 Running the App

```bash
python main.py
```

- **The Purple Box** — Keep your hand inside the boundary box shown on the webcam feed. This zone maps to your full screen.
- **Exit** — Press `Q` while the webcam window is focused to quit safely.

---

## ⚙️ Configuration

Tweak the feel of the mouse by editing the `Config` class at the top of `main.py`:

```python
SMOOTHING      = 5     # Higher = smoother cursor, lower = faster response
CLICK_THRESHOLD = 40   # Pinch distance in pixels to trigger a click
SCROLL_DELAY   = 0.15  # Seconds between scroll ticks (increase to slow scrolling)
SCROLL_SPEED   = 2     # Lines scrolled per tick
```

---

## 📁 Project Structure

```
ai-virtual-mouse/
├── main.py          # Entry point — camera loop, gesture logic, cursor control
├── hand_tracker.py  # MediaPipe wrapper — landmark detection & finger state
└── README.md
```

---

## 🔮 Roadmap

- [ ] Right-click gesture
- [ ] Double-click support
- [ ] Multi-hand tracking
- [ ] Drag & drop gesture
- [ ] Configurable gesture mapping via JSON

---

## 🤝 Related Projects

This project is part of a growing portfolio of gesture-controlled AI tools:

- 🎨 **AI Air-Canvas** — Draw in the air using hand tracking
- 🎮 **AI Game Controller** — Control games with hand gestures
- 🎻 **Virtual Orchestra** — Play instruments through motion

---

*Created by [@LikiLabs](https://github.com/LikiLabs)*
