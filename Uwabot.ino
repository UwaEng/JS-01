// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,recieve) type, 1 for dom (control,send) type
#define SUB 0
#define DOM 1
#define PROGTYPE SUB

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
  //while(true) {digitalWrite(PINMD0, LOW);digitalWrite(PINMD1, LOW);delay(120);};

  loraConfig();

  loraWorkMode();

  digitalWrite(PINLED, HIGH);
  DebugSerial.println("INFO: Lora module setup complete, entered work mode");
  #if PROGTYPE == SUB
    DebugSerial.println("SUB started");
  #elif PROGTYPE == DOM
    DebugSerial.println("DOM start");
  #else
    #error PROGTYPE must be 0 or 1
  #endif
}

void loop() {
  #if PROGTYPE == DOM
    LoraSerial.write((byte)25);
    LoraSerial.write((byte)25);
    LoraSerial.write((byte)20);

    LoraSerial.println("Hello world!");
    DebugSerial.print("sent ");
    delay(2000);
  #elif PROGTYPE == SUB
    if (LoraSerial.available() > 0) {
      String msg = LoraSerial.readStringUntil('\n');
      DebugSerial.println(msg);
    }
    delay(1000);
  #else
    #error PROGTYPE must be 0 or 1
  #endif
}
