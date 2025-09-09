import cv2
import mediapipe as mp
import pyautogui
import threading
import math
import time

running = True
prev_x, prev_y = 0, 0
click_time = 0

# Mediapipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

screen_w, screen_h = pyautogui.size()

def distance(p1, p2):
    return math.hypot(p2[0]-p1[0], p2[1]-p1[1])

def start_gestures():
    """Start gesture control in background thread"""
    def gesture_thread():
        global running, prev_x, prev_y, click_time
        cap = cv2.VideoCapture(0)
        smooth_factor = 0.4   # Increase for faster cursor
        speed_multiplier = 1.3
        pinch_threshold = 40
        scroll_threshold = 30

        while running:
            ret, frame = cap.read()
            if not ret:
                continue

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(frame_rgb)

            action_text = ""

            if result.multi_hand_landmarks:
                hand_landmarks = result.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Index fingertip
                curr_x = hand_landmarks.landmark[8].x * screen_w * speed_multiplier
                curr_y = hand_landmarks.landmark[8].y * screen_h * speed_multiplier

                # Smooth cursor
                prev_x = prev_x + (curr_x - prev_x) * smooth_factor
                prev_y = prev_y + (curr_y - prev_y) * smooth_factor
                pyautogui.moveTo(prev_x, prev_y)

                # Pinch click (thumb tip 4 & index 8)
                thumb = (hand_landmarks.landmark[4].x * screen_w,
                         hand_landmarks.landmark[4].y * screen_h)
                index = (hand_landmarks.landmark[8].x * screen_w,
                         hand_landmarks.landmark[8].y * screen_h)

                if distance(thumb, index) < pinch_threshold:
                    if time.time() - click_time > 0.5:
                        pyautogui.click()
                        action_text = "Click!"
                        click_time = time.time()

                # Two-finger scroll (index + middle)
                middle = (hand_landmarks.landmark[12].x * screen_w,
                          hand_landmarks.landmark[12].y * screen_h)
                scroll_dist = index[1] - middle[1]
                if abs(scroll_dist) > scroll_threshold:
                    pyautogui.scroll(int(-scroll_dist))
                    action_text = "Scrolling"

                # Three-finger right-click (index + middle + ring)
                ring = (hand_landmarks.landmark[16].x * screen_w,
                        hand_landmarks.landmark[16].y * screen_h)
                fingers_y = [index[1], middle[1], ring[1]]
                if max(fingers_y) - min(fingers_y) < 30:
                    if time.time() - click_time > 0.5:
                        pyautogui.click(button='right')
                        action_text = "Right Click"
                        click_time = time.time()

            # Display action text
            if action_text:
                cv2.putText(frame, action_text, (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

            cv2.imshow("Gesture Control", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                running = False
                break

        cap.release()
        cv2.destroyAllWindows()

    t = threading.Thread(target=gesture_thread, daemon=True)
    t.start()

def stop_gestures():
    global running
    running = False
