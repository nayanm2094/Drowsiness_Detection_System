DROWSINESS DETECTION SYSTEM
===========================

This project is a real-time drowsiness detection system using computer vision techniques. It monitors the user’s eye aspect ratio through a webcam feed and triggers an alert if signs of drowsiness are detected.


PROJECT STRUCTURE
-----------------
Drowsiness detection/
│
├── alarm-301729.mp3        -> Sound file for alert
├── app.py                  -> Flask app script to run a web interface
├── realtime.py             -> Script for running real-time detection using OpenCV
└── templates/
    └── index.html          -> HTML page for the Flask app


HOW TO RUN
----------

1. Install Dependencies
   ---------------------
   Make sure you have Python installed. Then run the following:
   pip install opencv-python dlib imutils flask

   Note: dlib may require Visual Studio Build Tools on Windows.

2. Run Real-Time Detection (Desktop Mode)
   --------------------------------------
   To use the desktop version with your webcam:
   python realtime.py

   What it does:
   - Opens your webcam
   - Monitors your eye aspect ratio
   - Plays an alarm if drowsiness is detected

3. Run the Web App Version
   ------------------------
   To use the web-based version:
   python app.py

   Then open your browser and go to:
   http://127.0.0.1:5000/


HOW IT WORKS
------------
- Uses dlib facial landmarks to detect eyes
- Calculates the eye aspect ratio (EAR) to determine if eyes are closing
- Triggers an alarm if EAR stays below a defined threshold for a number of frames


REQUIREMENTS
------------
- Python 3.6 or later
- OpenCV
- dlib
- imutils
- Flask

You can install these manually with:
pip install opencv-python dlib imutils flask

If you have a requirements.txt file, you can also use:
pip install -r requirements.txt


DATASET
-------
No dataset is required. The system uses a live webcam feed to detect drowsiness in real time.


ALERT SYSTEM
------------
The alarm sound file "alarm-301729.mp3" will be played whenever drowsiness is detected.


NOTES
-----
- Make sure your webcam is connected and working
- Good lighting improves detection accuracy
- This system has been tested with a standard laptop webcam


CONTACT
-------
For questions or improvements, please contact the developer or project maintainer.
