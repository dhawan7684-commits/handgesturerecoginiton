import cv2
import mediapipe as mp

# --- INITIALIZATION ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Camera Setup
cap = cv2.VideoCapture(0)
wCam, hCam = 640, 480
cap.set(3, wCam)
cap.set(4, hCam)

print("Drone Control System Started...")
print("Press 'q' to exit.")

def get_fingers(lm_list):
    """
    Returns a list of 5 numbers (0 or 1) representing [Thumb, Index, Middle, Ring, Pinky]
    """
    fingers = []
    
    # 1. Thumb (Right Hand)
    # Check if tip (4) is to the LEFT of the knuckle (3)
    if lm_list[4][0] < lm_list[3][0]: 
        fingers.append(1)
    else:
        fingers.append(0)

    # 2. Other 4 Fingers
    # Check if tip is ABOVE the pip joint (y coordinate is smaller)
    tip_ids = [8, 12, 16, 20]
    for id in tip_ids:
        if lm_list[id][1] < lm_list[id - 2][1]:
            fingers.append(1)
        else:
            fingers.append(0)
            
    return fingers

while True:
    success, img = cap.read()
    if not success: break

    # Flip image for mirror view
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    command = "HOVERING"
    color = (255, 0, 0) # Blue (Default)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            # Get Landmarks
            lm_list = []
            h, w, c = img.shape
            for id, lm in enumerate(hand_lms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([cx, cy])

            if len(lm_list) != 0:
                fingers = get_fingers(lm_list)
                # fingers = [Thumb, Index, Middle, Ring, Pinky]

                # --- GESTURE LOGIC START ---

                # 1. STOP: All 5 fingers Open
                if fingers[1:] == [1, 1, 1, 1]: 
                    command = "STOP / LAND"
                    color = (0, 0, 255) # Red

                # 2. UP: Only Index Finger Open
                elif fingers[1:] == [1, 0, 0, 0]:
                    command = "GO UP"
                    color = (0, 255, 0) # Green

                # 3. RIGHT: Pinky Finger pointing Right
                # (Pinky Open, others closed)
                elif fingers[1:] == [0, 0, 0, 1]:
                    command = "GO RIGHT"
                    color = (0, 255, 0)

                # 4. LEFT: Thumb pointing Left
                # (Thumb Open, others closed)
                elif fingers == [1, 0, 0, 0, 0]:
                    command = "GO LEFT"
                    color = (0, 255, 0)

                # 5. DOWN: Fist (All Closed)
                elif fingers[1:] == [0, 0, 0, 0]:
                    command = "GO DOWN"
                    color = (255, 255, 0) # Cyan

                # 6. FORWARD: Index + Middle (Peace Sign)
                elif fingers[1:] == [1, 1, 0, 0]:
                    command = "MOVE FORWARD"
                    color = (0, 255, 0)

                # 7. BACKWARD: 3 Fingers (Index + Middle + Ring) [UPDATED]
                elif fingers[1:] == [1, 1, 1, 0]:
                    command = "MOVE BACKWARD"
                    color = (0, 255, 0)
                
                # 8. FLIP: Rock Sign (Index + Pinky)
                elif fingers[1:] == [1, 0, 0, 1]:
                    command = "FLIP"
                    color = (255, 0, 255) # Purple

    # Draw UI
    cv2.rectangle(img, (0, 0), (640, 80), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, f"CMD: {command}", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, color, 3)

    cv2.imshow("Drone Control", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()