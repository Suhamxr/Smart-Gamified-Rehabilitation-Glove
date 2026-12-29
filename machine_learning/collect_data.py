import serial
import sys
import csv
import time

arduino = serial.Serial(
    port=sys.argv[1],
    baudrate=115200,
    timeout=1
)

# GESTURES
gestures = ["Rest", "Index", "Middle", "Both"]

# TRAINING DATA SETTINGS
repetitions = 5
samples_per_gesture = 50

# OPEN CSV FILE
file = open("evaluation_data.csv", "a", newline="")

writer = csv.writer(file)

# ADD COLUMN HEADINGS
if file.tell() == 0:
    writer.writerow([
        "index_value",
        "middle_value",
        "gesture",
        "recording_id"
    ])

# REPEAT 10 TIMES
for repetition in range(repetitions):

    print("\nRepetition:", repetition + 1)

    # LOOP THROUGH EACH GESTURE
    for gesture in gestures:

        print("\nPREPARE:", gesture)

        # TIME TO POSITION FINGERS
        time.sleep(3)

        # CLEAR OLD READINGS
        arduino.reset_input_buffer()

        # UNIQUE RECORDING ID
        recording_id = time.time_ns()

        samples = 0

        print("Recording...")

        while samples < samples_per_gesture:

            data = arduino.readline().decode(
                errors="ignore"
            ).strip()

            if data:

                values = data.split(",")

                if len(values) == 2:

                    try:
                        index_value = int(values[0])
                        middle_value = int(values[1])

                    except ValueError:
                        continue

                    # SAVE SAMPLE
                    writer.writerow([
                        index_value,
                        middle_value,
                        gesture,
                        recording_id
                    ])

                    samples += 1

        file.flush()

        print("50 samples saved!")
        print("Relax fingers\n")

        time.sleep(3)

print("\nData collection complete!")

file.close()
arduino.close()