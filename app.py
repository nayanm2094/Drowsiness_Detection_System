from flask import Flask, render_template, Response
import cv2
import mediapipe as mp
import numpy as np
import pygame
import threading
import time
from scipy.spatial import distance

app = Flask(__name__)

# Alarm setup
pygame.mixer.init()
pygame.mixer.music.load("alarm-301729.mp3")

alarm_on = False
alarm_start_time = 0
frame_counter = 0
EAR_THRESHOLD = 0.21
CONSEC_FRAMES = 40
exit_program = False
ALARM_DURATION = 5  # seconds

# Eye landmarks
LEFT_TOP, LEFT_BOTTOM, LEFT_LEFT, LEFT_RIGHT = 159, 145, 33, 133
RIGHT_TOP, RIGHT_BOTTOM, RIGHT_LEFT, RIGHT_RIGHT = 386, 374, 362, 263

# MediaPipe face mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True)

# EAR calculation
def calculate_ear(top, bottom, left, right):
    vertical = distance.euclidean(top, bottom)
    horizontal = distance.euclidean(left, right)
    return vertical / horizontal

# Alarm thread
def sound_alarm():
    pygame.mixer.music.play(-1)  # loop
    while alarm_on and not exit_program:
        time.sleep(0.1)
    pygame.mixer.music.stop()

# Video stream
def gen_frames():
    global frame_counter, alarm_on, alarm_start_time
    cap = cv2.VideoCapture(0)
    while True:
        success, frame = cap.read()
        if not success:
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

            # Draw landmarks
            for idx in [LEFT_TOP, LEFT_BOTTOM, LEFT_LEFT, LEFT_RIGHT, RIGHT_TOP, RIGHT_BOTTOM, RIGHT_LEFT, RIGHT_RIGHT]:
                cx, cy = get_point(idx)
                cv2.circle(frame, (cx, cy), 2, (0, 255, 0), -1)

            if avg_ear < EAR_THRESHOLD:
                frame_counter += 1
                if frame_counter >= CONSEC_FRAMES and not alarm_on:
                    alarm_on = True
                    alarm_start_time = time.time()
                    threading.Thread(target=sound_alarm, daemon=True).start()
                cv2.putText(frame, "DROWSINESS ALERT!", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)
            else:
                frame_counter = 0
                if alarm_on and (time.time() - alarm_start_time > ALARM_DURATION):
                    alarm_on = False  # Stop alarm only after 3 seconds

            cv2.putText(frame, f"EAR: {avg_ear:.3f}", (450, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True)
