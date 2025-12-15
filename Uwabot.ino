// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,recieve) type, 1 for dom (control,send) type
#define SUB 0
#define DOM 1
#define PROGTYPE SUB

#include "configLora.h"

#if PROGTYPE == SUB
  #include "sub.h"
#elif PROGTYPE == DOM
  #include "dom.h"
#else
  #error PROGTYPE must be 0 or 1
#endif

extern SoftwareSerial LoraSerial;

void setup() {
  // Init Lora
  // Setup
  pinMode(PINMD0, OUTPUT);
  pinMode(PINMD1, OUTPUT);
  pinMode(PINLED, OUTPUT);
  LoraSerial.begin(9600);
  LoraSerial.setTimeout(1000);
  DebugSerial.begin(9600);
  DebugSerial.setTimeout(1000);

  DebugSerial.println();

  // Init Special Pins
  #if PROGTYPE == SUB
    pinMode(PINMOTOR0, OUTPUT);
    pinMode(PINMOTOR1, OUTPUT);
    pinMode(PINMOTOR2, OUTPUT);
    pinMode(PINMOTOR3, OUTPUT);
  #elif PROGTYPE == DOM
    // nothing for now
  #endif


  loraConfig();

  loraWorkMode();

  digitalWrite(PINLED, HIGH);
  // Note: F() macro stores the string in the program instead of in RAM, which saves up the valuable memory in Arduino
  // All constant strings in this program will be used this way
  DebugSerial.println(F("INFO: Lora module setup complete, entered work mode"));
  #if PROGTYPE == SUB
    DebugSerial.println(F("SUB started"));
  #elif PROGTYPE == DOM
    DebugSerial.println(F("DOM start"));
    loraSendPing();
  #endif
}

void loop() {
  #if PROGTYPE == SUB
    /*
    if (LoraSerial.available() > 0) {
      String msg = LoraSerial.readStringUntil('\n');
      DebugSerial.println(msg);
    }
    */
    subLoraAction();
    delay(10);
  #elif PROGTYPE == DOM
    domLoraAction();
    delay(10);
  #endif
}
