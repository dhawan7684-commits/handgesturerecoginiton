# Hand Gesture Drone Controller

This project uses computer vision (OpenCV + MediaPipe) to control a drone using hand gestures. It recognizes specific finger patterns to trigger flight commands like "Land," "Move Forward," or "Flip."

## 🎮 Gestures & Commands

The system uses the **Right Hand** for control:

| Gesture | Command | Description |
| :--- | :--- | :--- |
| **Open Palm** ✋ | `STOP / LAND` | Emergency stop instantly. |
| **Fist** ✊ | `GO DOWN` | Descend altitude. |
| **Index Finger Up** ☝️ | `GO UP` | Ascend altitude. |
| **Index + Middle (Peace)** ✌️ | `MOVE FORWARD` | Fly forward. |
| **3 Fingers Up** 🤟 | `MOVE BACKWARD` | Fly backward (Index, Middle, Ring up). |
| **Pinky Right** 🤙 | `GO RIGHT` | Move right (Pinky extended). |
| **Thumb Left** 👍 | `GO LEFT` | Move left (Thumb extended). |
| **Rock Sign** 🤘 | `FLIP` | Perform a flip (Index + Pinky up). |