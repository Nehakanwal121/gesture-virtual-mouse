import cv2
import mediapipe as mp
import pyautogui
import threading
import math
import time

# Global variables
running = True
prev_x, prev_y = 0, 0
click_time = 0
pinch_start_time = None
pinch_held = False
double_click_time = 0

# Mediapipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

screen_w, screen_h = pyautogui.size()

# Gesture parameters (optimized for fast & smooth)
smooth_factor = 0.5       # cursor smoothing (higher=faster)
pinch_threshold = 40       # pinch distance for click
pinch_hold_time = 0.08     # hold duration for click (seconds)
scroll_threshold = 15      # minimum movement to trigger scroll
right_click_threshold = 25 # max distance between 3 fingers for right-click
scroll_min_distance = 20   # minimum two-finger distance to scroll

def distance(p1, p2):
    return math.hypot(p2[0]-p1[0], p2[1]-p1[1])

def start_gestures():
    """Start gesture control in background thread"""
    def gesture_thread():
        global running, prev_x, prev_y, click_time, pinch_start_time, pinch_held, double_click_time
        cap = cv2.VideoCapture(0)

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

                # Cursor control using index fingertip
                index_tip = (hand_landmarks.landmark[8].x * screen_w,
                             hand_landmarks.landmark[8].y * screen_h)
                prev_x = prev_x + (index_tip[0] - prev_x) * smooth_factor
                prev_y = prev_y + (index_tip[1] - prev_y) * smooth_factor
                pyautogui.moveTo(prev_x, prev_y)

                # Pinch click (thumb + index)
                thumb_tip = (hand_landmarks.landmark[4].x * screen_w,
                             hand_landmarks.landmark[4].y * screen_h)
                pinch_distance = distance(thumb_tip, index_tip)
                current_time = time.time()

                if pinch_distance < pinch_threshold:
                    if pinch_start_time is None:
                        pinch_start_time = current_time
                    elif current_time - pinch_start_time > pinch_hold_time:
                        if not pinch_held:
                            # Detect double click
                            if current_time - double_click_time < 0.4:  # double-click threshold
                                pyautogui.doubleClick()
                                action_text = "Double Click!"
                            else:
                                pyautogui.click()
                                action_text = "Click!"
                            click_time = current_time
                            pinch_held = True
                            double_click_time = current_time
                else:
                    pinch_start_time = None
                    pinch_held = False

                # Two-finger scroll (index + middle)
                middle_tip = (hand_landmarks.landmark[12].x * screen_w,
                              hand_landmarks.landmark[12].y * screen_h)
                two_finger_dist = abs(index_tip[1] - middle_tip[1])
                if two_finger_dist > scroll_min_distance:
                    scroll_amount = int((middle_tip[1] + index_tip[1]) / 2 - prev_y)
                    if abs(scroll_amount) > scroll_threshold:
                        pyautogui.scroll(-scroll_amount)  # negative = down, positive = up
                        action_text = "Scrolling"

                # Three-finger right-click (index + middle + ring)
                ring_tip = (hand_landmarks.landmark[16].x * screen_w,
                            hand_landmarks.landmark[16].y * screen_h)
                fingers_y = [index_tip[1], middle_tip[1], ring_tip[1]]
                if max(fingers_y) - min(fingers_y) < right_click_threshold:
                    if current_time - click_time > 0.3:
                        pyautogui.click(button='right')
                        action_text = "Right Click"
                        click_time = current_time

            # Show action text
            if action_text:
                cv2.putText(frame, action_text, (50,50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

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
