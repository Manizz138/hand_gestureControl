import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ── MediaPipe setup ──────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# ── Volume control setup ─────────────────────────────────────
devices = AudioUtilities.GetSpeakers()
volume = devices.EndpointVolume
vol_range = volume.GetVolumeRange()
min_vol, max_vol = vol_range[0], vol_range[1]

# ── Webcam ───────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
last_action_time = 0
COOLDOWN = 1.5


# ── Finger detection ─────────────────────────────────────────
def fingers_up(lm):
    tips = [4, 8, 12, 16, 20]
    base = [3, 6, 10, 14, 18]
    fingers = []
    if lm[tips[0]].x < lm[base[0]].x:
        fingers.append(1)
    else:
        fingers.append(0)
    for i in range(1, 5):
        if lm[tips[i]].y < lm[base[i]].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers


# ── Pinch detection (separate from finger patterns) ──────────
def is_pinching(lm):
    thumb = lm[4]
    index = lm[8]
    dist = np.hypot(thumb.x - index.x, thumb.y - index.y)
    return dist < 0.05, dist  # True if pinching, plus raw distance


# ── Volume via pinch distance ────────────────────────────────
def set_volume_by_pinch(lm):
    _, dist = is_pinching(lm)
    vol = np.interp(dist, [0.02, 0.30], [min_vol, max_vol])
    volume.SetMasterVolumeLevel(vol, None)
    return int(np.interp(dist, [0.02, 0.30], [0, 100]))


# ── Main loop ────────────────────────────────────────────────
while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    gesture_label = "No hand detected"

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks,
                                   mp_hands.HAND_CONNECTIONS)
            lm = hand_landmarks.landmark
            fingers = fingers_up(lm)
            pinching, pinch_dist = is_pinching(lm)
            now = time.time()
            cooldown_ready = now - last_action_time > COOLDOWN

            # ── Volume (runs continuously, no cooldown) ──────
            if pinching:
                vol_pct = set_volume_by_pinch(lm)
                gesture_label = f"Volume: {vol_pct}%"

            # ── All other gestures need cooldown ─────────────
            elif cooldown_ready:

                # Open palm → Minimize
                if fingers == [1, 1, 1, 1, 1]:
                    pyautogui.hotkey('win', 'down')
                    gesture_label = "Minimize window"
                    last_action_time = now

                # Fist → Maximize
                elif fingers == [0, 0, 0, 0, 0]:
                    pyautogui.hotkey('win', 'up')
                    gesture_label = "Maximize window"
                    last_action_time = now

                # Index only (right hand) → Next tab
                elif fingers == [0, 1, 0, 0, 0]:
                    pyautogui.hotkey('ctrl', 'tab')
                    gesture_label = "Next tab →"
                    last_action_time = now

                # Peace sign (right hand) → Previous tab
                elif fingers == [0, 1, 1, 0, 0]:
                    pyautogui.hotkey('ctrl', 'shift', 'tab')
                    gesture_label = "Previous tab ←"
                    last_action_time = now

                # Index only (left hand) → Switch window
                elif fingers == [1, 1, 0, 0, 0]:
                    pyautogui.hotkey('alt', 'tab')
                    gesture_label = "Switch window"
                    last_action_time = now

                else:
                    gesture_label = f"Fingers: {fingers}"

            else:
                # Cooldown active — show countdown
                remaining = COOLDOWN - (now - last_action_time)
                gesture_label = f"Cooldown: {remaining:.1f}s"

    # ── On-screen display ────────────────────────────────────
    cv2.rectangle(frame, (0, 0), (420, 50), (0, 0, 0), -1)
    cv2.putText(frame, gesture_label, (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 100), 2)

    cv2.imshow("Gesture Control - Press Q to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()