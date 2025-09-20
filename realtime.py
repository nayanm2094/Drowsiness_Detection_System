import cv2
import mediapipe as mp
import numpy as np
from scipy.spatial import distance
import threading
import pygame
import time

# === Global Flags === 
alarm_on = False
exit_program = False
frame_counter = 0

# === Initialize Pygame Mixer ===
pygame.mixer.init()
pygame.mixer.music.load("alarm-301729.mp3")  

# === Alarm Thread Function ===
def sound_alarm():
    global alarm_on
    if not exit_program:
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy() and not exit_program:
            time.sleep(0.1)
    pygame.mixer.music.stop()
    alarm_on = False

# === EAR Calculation ===
def calculate_ear(top, bottom, left, right):
    vertical = distance.euclidean(top, bottom)
    horizontal = distance.euclidean(left, right)
    return vertical / horizontal

# === Thresholds ===
EAR_THRESHOLD = 0.21
CONSEC_FRAMES = 40

# === Landmark Indices ===
LEFT_TOP = 159
LEFT_BOTTOM = 145
LEFT_LEFT = 33
LEFT_RIGHT = 133
RIGHT_TOP = 386
RIGHT_BOTTOM = 374
RIGHT_LEFT = 362
RIGHT_RIGHT = 263

# === MediaPipe FaceMesh ===
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True)

# === Start Camera ===
cap = cv2.VideoCapture(0)
print("[INFO] Starting webcam... Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark

        def get_point(index):
            return int(landmarks[index].x * w), int(landmarks[index].y * h)

        left_ear = calculate_ear(get_point(LEFT_TOP), get_point(LEFT_BOTTOM), get_point(LEFT_LEFT), get_point(LEFT_RIGHT))
        right_ear = calculate_ear(get_point(RIGHT_TOP), get_point(RIGHT_BOTTOM), get_point(RIGHT_LEFT), get_point(RIGHT_RIGHT))
        avg_ear = (left_ear + right_ear) / 2.0

        # Draw eye points
        for idx in [LEFT_TOP, LEFT_BOTTOM, LEFT_LEFT, LEFT_RIGHT, RIGHT_TOP, RIGHT_BOTTOM, RIGHT_LEFT, RIGHT_RIGHT]:
            cx, cy = get_point(idx)
            cv2.circle(frame, (cx, cy), 2, (0, 255, 0), -1)

        # Drowsiness detection logic
        if avg_ear < EAR_THRESHOLD:
            frame_counter += 1
            if frame_counter >= CONSEC_FRAMES and not alarm_on:
                alarm_on = True
                threading.Thread(target=sound_alarm, daemon=True).start()
            cv2.putText(frame, "DROWSINESS ALERT!", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)
        else:
            frame_counter = 0

        cv2.putText(frame, f"EAR: {avg_ear:.3f}", (450, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.imshow("Drowsiness Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        exit_program = True
        break

# === Cleanup ===
pygame.mixer.music.stop()
cap.release()
cv2.destroyAllWindows()
print("[INFO] Exiting program.")
