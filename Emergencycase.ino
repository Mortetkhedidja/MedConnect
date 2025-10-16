int ledPin = 13;

void setup() {
  pinMode(ledPin, OUTPUT);
  Serial.begin(9600);
}

void loop() {
   
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == '1') {
    
      digitalWrite(ledPin, HIGH);  // turn ON LED
    }
    else if (cmd == '0') {
      digitalWrite(ledPin, LOW);   // turn OFF LED
    }
  }
}
