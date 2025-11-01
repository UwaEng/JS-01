// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,recieve) type, 1 for dom (control,send) type
#define PROGTYPE 0

#include "configLora.h"

extern SoftwareSerial LoraSerial;

void setup() {
  // Init Lora
  // Setup
  pinMode(PINMD0, OUTPUT);
  pinMode(PINMD1, OUTPUT);
  pinMode(PINLED, OUTPUT);
  LoraSerial.begin(9600);
  DebugSerial.begin(9600);
  DebugSerial.println();
  
  // debug purpose only, remove this line
  // while(true) {digitalWrite(PINMD0, LOW);digitalWrite(PINMD1, LOW);delay(120);};

  loraConfig();

  loraWorkMode();

  digitalWrite(PINLED, HIGH);
  DebugSerial.println("INFO: Lora module setup complete, entered work mode");
}

void loop() {
}
