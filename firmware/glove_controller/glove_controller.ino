// FLEX SENSOR PINS
const int indexFinger = A0;
const int middleFinger = A1;

void setup() {
    Serial.begin(115200);
    analogReadResolution(12);
}

void loop() {

    // READ FLEX SENSORS
    int indexValue = analogRead(indexFinger);
    int middleValue = analogRead(middleFinger);

    // SEND DATA IN CSV FORMAT
    Serial.print(indexValue);
    Serial.print(",");
    Serial.println(middleValue);

    delay(20); //20 ms per reading - - 50 x 20 ms = 1000ms or 1 s - 50 samples/second 
    //50 Hz sampling freq (50 samples per second)
}