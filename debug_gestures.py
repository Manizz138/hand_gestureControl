import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

cap = cv2.VideoCapture(0)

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

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            lm = hand_landmarks.landmark
            fingers = fingers_up(lm)

            # Print to terminal live
            print(f"Fingers: {fingers}  -->  thumb={fingers[0]} index={fingers[1]} middle={fingers[2]} ring={fingers[3]} pinky={fingers[4]}")

            # Show on screen
            cv2.rectangle(frame, (0, 0), (500, 50), (0,0,0), -1)
            cv2.putText(frame, str(fingers), (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 100), 2)

    cv2.imshow("Debug - Press Q to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()