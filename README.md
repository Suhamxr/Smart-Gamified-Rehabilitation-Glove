# Smart Rehabilitation Glove with Gamified Therapy

A wearable rehabilitation glove prototype that turns hand mobility practice and strengthening into game form. Two flex sensors and an MPU6050 control a 4-lane piano tile game: index and middle finger flexation determine tile hits, while wrist tilt switches between lane pairs.

An **Arduino UNO R4 WiFi**, powered by a **32-bit Renesas RA4M1 (Arm® Cortex®-M4) microcontroller**, streams sensor readings over USB. A Random Forest classifier recognizes four gestures, and SQLite stores scores, finger accuracy, and streaks.

## SETUP

1. Upload `GloveController.ino` in Arduino IDE and close Serial Monitor.
2. From the project folder, run the follwoing commands.

```powershell
py -m pip install -r requirements.txt
py main.py <arduino port>  ex: py main.py COM4
```

## BEGIN PLAY

Click **START** and hold still to calibrate. Tilt wrist to select the left or right lane pair. Bend the indicated finger when the piano tile reaches the brown line at the bottom of the screen. Press **C** to recalibrate or **Esc** to view results.

