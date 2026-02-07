import cv2
import mediapipe as mp

# --- SETUP ---
mp_hands = mp.solutions.hands
# We only want to detect 1 hand for drone control to avoid confusion
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# 0 = Simulator Mode (Prints to screen)
# 1 = Real Drone Mode (We will add this later)
MODE = 0 

# Camera Setup
cap = cv2.VideoCapture(0)
cap.set(3, 640) # Width
cap.set(4, 480) # Height

print("Drone Control System Starting...")
print("SHOW PALM to STOP. SHOW FIST to FLY.")

while True:
    success, img = cap.read()
    if not success:
        break

    # Flip image so it acts like a mirror
    img = cv2.flip(img, 1)
    
    # MediaPipe needs RGB, OpenCV uses BGR
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    status = "SEARCHING..."
    color = (255, 0, 0) # Blue

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw the skeleton on the hand
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # --- COUNT FINGERS LOGIC ---
            # We need to check if fingers are up or down.
            # Points: 4(Thumb), 8(Index), 12(Middle), 16(Ring), 20(Pinky)
            
            lm_list = []
            h, w, c = img.shape
            for id, lm in enumerate(hand_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append((cx, cy))

            if len(lm_list) != 0:
                fingers = []

                # Thumb Logic (Right hand logic - check x coordinate)
                if lm_list[4][0] > lm_list[3][0]:
                    fingers.append(1)
                else:
                    fingers.append(0)

                # 4 Fingers Logic (Check y coordinate - tip above knuckle)
                # Tips are IDs [8, 12, 16, 20]
                for id in [8, 12, 16, 20]:
                    if lm_list[id][1] < lm_list[id - 2][1]:
                        fingers.append(1) # Finger is OPEN
                    else:
                        fingers.append(0) # Finger is CLOSED

                total_fingers = fingers.count(1)

                # --- DRONE COMMANDS ---
                if total_fingers == 5:
                    status = "!!! STOP / LAND !!!"
                    color = (0, 0, 255) # Red for danger
                    # later we will add: drone.land()
                elif total_fingers == 0:
                    status = "FLYING / HOVER"
                    color = (0, 255, 0) # Green for good
                    # later we will add: drone.takeoff()
                else:
                    status = f"Gesturing... ({total_fingers})"
                    color = (0, 255, 255) # Yellow

    # Display the Status on screen
    cv2.rectangle(img, (0,0), (640, 60), color, cv2.FILLED)
    cv2.putText(img, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

    cv2.imshow("Drone Gesture Control", img)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()