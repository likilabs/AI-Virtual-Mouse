import cv2
import numpy as np
import pyautogui
import time
import math

# --- ROBUST IMPORT SECTION ---
import mediapipe as mp
try:
    import mediapipe.python.solutions.hands as mp_hands # type: ignore
    import mediapipe.python.solutions.drawing_utils as mp_draw # type: ignore
except ImportError:
    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

# --- CONFIGURATION ---
class Config:
    CAM_WIDTH, CAM_HEIGHT = 640, 480
    FRAME_REDUCTION = 100       
    SMOOTHING = 5               
    CLICK_THRESHOLD = 40        
    
    # --- SCROLL CONTROL ---
    SCROLL_DELAY = 0.15     # Seconds to wait between scrolls (Higher = Slower)
    SCROLL_SPEED = 2        # How much to scroll per tick (Lower = Slower)
    
    # Colors (BGR)
    COLOR_MOUSE = (255, 0, 255) 
    COLOR_CLICK = (0, 255, 0)   
    COLOR_LOCKED = (0, 0, 255) 

class HandDetector:
    def __init__(self, maxHands=1):
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=maxHands,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mpDraw = mp_draw
        self.tipIds = [4, 8, 12, 16, 20] 

    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)
        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
        return img

    def findPosition(self, img):
        self.lmList = []
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[0]
            for id, lm in enumerate(myHand.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lmList.append([id, cx, cy])
        return self.lmList

    def fingersUp(self):
        fingers = []
        if len(self.lmList) == 0: return []

        # Thumb
        if self.lmList[self.tipIds[0]][1] < self.lmList[self.tipIds[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # 4 Fingers
        for id in range(1, 5):
            if self.lmList[self.tipIds[id]][2] < self.lmList[self.tipIds[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers

    def getDistance(self, p1, p2, img=None):
        x1, y1 = self.lmList[p1][1], self.lmList[p1][2]
        x2, y2 = self.lmList[p2][1], self.lmList[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        length = math.hypot(x2 - x1, y2 - y1)
        if img is not None:
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)
        return length, img, [x1, y1, x2, y2, cx, cy]

def main():
    cap = cv2.VideoCapture(0)
    cap.set(3, Config.CAM_WIDTH)
    cap.set(4, Config.CAM_HEIGHT)
    
    detector = HandDetector(maxHands=1)
    screen_w, screen_h = pyautogui.size()
    
    p_loc_x, p_loc_y = 0, 0
    c_loc_x, c_loc_y = 0, 0
    
    # State variables for timing
    last_scroll_time = 0
    
    pyautogui.PAUSE = 0
    pyautogui.FAILSAFE = False

    print("AI Mouse System Started. Press 'q' to exit.")

    while True:
        success, img = cap.read()
        if not success: break
        img = cv2.flip(img, 1) 
        img = detector.findHands(img)
        lmList = detector.findPosition(img)
        
        cv2.rectangle(img, (Config.FRAME_REDUCTION, Config.FRAME_REDUCTION), 
                     (Config.CAM_WIDTH - Config.FRAME_REDUCTION, Config.CAM_HEIGHT - Config.FRAME_REDUCTION),
                     (255, 255, 255), 2)
        
        status_text = "Status: Searching..."
        
        if len(lmList) != 0:
            x1, y1 = lmList[8][1:]  
            fingers = detector.fingersUp()
            
            # --- MODE 1: MOVING (Index Up, Middle Down) ---
            if fingers[1] == 1 and fingers[2] == 0:
                status_text = "MOVING"
                
                x3 = np.interp(x1, (Config.FRAME_REDUCTION, Config.CAM_WIDTH - Config.FRAME_REDUCTION), (0, screen_w))
                y3 = np.interp(y1, (Config.FRAME_REDUCTION, Config.CAM_HEIGHT - Config.FRAME_REDUCTION), (0, screen_h))

                c_loc_x = p_loc_x + (x3 - p_loc_x) / Config.SMOOTHING
                c_loc_y = p_loc_y + (y3 - p_loc_y) / Config.SMOOTHING

                try:
                    pyautogui.moveTo(int(c_loc_x), int(c_loc_y))
                    cv2.circle(img, (x1, y1), 15, Config.COLOR_MOUSE, cv2.FILLED)
                except: pass
                
                p_loc_x, p_loc_y = c_loc_x, c_loc_y
                
                # Click Logic
                length, img, _ = detector.getDistance(4, 8, img)
                if length < Config.CLICK_THRESHOLD:
                    cv2.circle(img, (x1, y1), 15, Config.COLOR_CLICK, cv2.FILLED)
                    pyautogui.click()
                    status_text = "CLICK!"

            # --- MODE 2: SCROLLING (Index + Middle Up) ---
            elif fingers[1] == 1 and fingers[2] == 1:
                status_text = "SCROLL MODE"
                cv2.circle(img, (x1, y1), 15, Config.COLOR_LOCKED, cv2.FILLED)
                
                # Time-based throttle to slow down scrolling
                if time.time() - last_scroll_time > Config.SCROLL_DELAY:
                    if y1 < Config.CAM_HEIGHT // 3:
                        pyautogui.scroll(Config.SCROLL_SPEED)
                        status_text = "SCROLL UP"
                        last_scroll_time = time.time() # Reset timer
                    elif y1 > (Config.CAM_HEIGHT // 3) * 2:
                        pyautogui.scroll(-Config.SCROLL_SPEED)
                        status_text = "SCROLL DOWN"
                        last_scroll_time = time.time() # Reset timer

        # Draw HUD
        cv2.rectangle(img, (0, 0), (Config.CAM_WIDTH, 60), (0, 0, 0), cv2.FILLED)
        cv2.putText(img, status_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        cv2.imshow("AI Virtual Mouse", img)
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()