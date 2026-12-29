#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;
// FLEX SENSOR PINS
const int indexFinger = A0;
const int middleFinger = A1;

// RESTING POSITION
float restingAngle = 0;

// WRIST TILT THRESHOLDS
const float leftThreshold = 25.0;
const float rightThreshold = -25.0;

// ACTIVE LANES
int laneOffset = 0;

// LOW-PASS FILTER
float filteredAngle = 0;
const float alpha = 0.2;

// TILT DURATION
unsigned long tiltStartTime = 0;
const unsigned long tiltDuration = 150;

int tiltDirection = 0;


// IMU CALIBRATION FUNCTION
void calibrateIMU() {

    Serial.println("Hold hand still");

    float totalY = 0;
    float totalZ = 0;

    // COLLECT 100 READINGS
    for (int i = 0; i < 100; i++) {

        sensors_event_t a, g, temp;

        mpu.getEvent(&a, &g, &temp);

        totalY += a.acceleration.y;
        totalZ += a.acceleration.z;

        delay(10);
    }

    // CALCULATE AVERAGES
    float averageY = totalY / 100;
    float averageZ = totalZ / 100;

    // CALCULATE RESTING ANGLE
    restingAngle = atan2(averageY, -averageZ) * 180.0 / PI;

    // RESET FILTER AND TILT TIMER
    filteredAngle = 0;
    tiltDirection = 0;
    tiltStartTime = millis();
    laneOffset = 0;

    Serial.print("New resting angle: ");
    Serial.println(restingAngle);

    Serial.println("Calibration complete!");
}


void setup() {

    Serial.begin(115200);

    analogReadResolution(12);

    // INITIALIZE I2C
    Wire.begin();

    // CHECK MPU CONNECTION
    if (!mpu.begin(0x68, &Wire)) {

        Serial.println("MPU6050 not detected");

        while (true) {
            delay(100);
        }
    }

    Serial.println("MPU6050 connected");

    // ALLOW TIME TO POSITION HAND
    Serial.println("Place hand in resting position");

    delay(3000);

    // AUTOMATIC CALIBRATION
    calibrateIMU();

    // INITIAL ACTIVE LANES
    Serial.println("LEFT");
}


void loop() {

    // MANUAL RECALIBRATION
    if (Serial.available() > 0) {

        char command = Serial.read();

        if (command == 'c' || command == 'C') {
            calibrateIMU();
            Serial.println("GAME_READY");
        }
    }


    // READ IMU MEASUREMENTS
    sensors_event_t a, g, temp;

    mpu.getEvent(&a, &g, &temp);


    // CALCULATE CURRENT ANGLE
    float currentAngle = atan2(
        a.acceleration.y,
        -a.acceleration.z
    ) * 180.0 / PI;


    // CALCULATE RELATIVE ANGLE
    float relativeAngle = currentAngle - restingAngle;


    // HANDLE ANGLE WRAPAROUND
    if (relativeAngle > 180) {
        relativeAngle -= 360;
    }
    else if (relativeAngle < -180) {
        relativeAngle += 360;
    }


    // LOW-PASS FILTER - SMOOTH WRIST MOVEMENT
    filteredAngle = alpha * relativeAngle
                  + (1 - alpha) * filteredAngle;


    // DETERMINE TILT DIRECTION
    int currentDirection = 0;

    if (filteredAngle > leftThreshold) {
        currentDirection = 1;
    }

    else if (filteredAngle < rightThreshold) {
        currentDirection = -1;
    }


    // RESET TIMER WHEN DIRECTION CHANGES
    if (currentDirection != tiltDirection) {

        tiltDirection = currentDirection;
        tiltStartTime = millis();
    }


    // REQUIRE SUSTAINED TILT FOR 150 MS
    if (millis() - tiltStartTime >= tiltDuration) {

        // SWITCH TO LANES 1 AND 2
        if (tiltDirection == 1 && laneOffset != 0) {

            laneOffset = 0;

        }

        // SWITCH TO LANES 3 AND 4
        else if (tiltDirection == -1 && laneOffset != 2) {

            laneOffset = 2;
        }
    }


    // READ FLEX SENSORS
    int indexValue = analogRead(indexFinger);
    int middleValue = analogRead(middleFinger);

    // SEND SENSOR DATA TO PYTHON
    Serial.print(indexValue);
    Serial.print(",");
    Serial.print(middleValue);
    Serial.print(",");
    Serial.println(laneOffset);

    delay(20);

}