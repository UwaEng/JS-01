// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,receive) type, 1 for dom (control,send) type
#define SUB 0
#define DOM 1
#define PROGTYPE DOM

#include "configLora.h"

#if PROGTYPE == SUB
  #include "sub.h"
#elif PROGTYPE == DOM
  #include "dom.h"
#else
  #error PROGTYPE must be 0 or 1 (SUB or DOM)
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
    digitalWrite(PINMOTOR0, LOW);
    digitalWrite(PINMOTOR1, LOW);
    digitalWrite(PINMOTOR2, LOW);
    digitalWrite(PINMOTOR3, LOW);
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
    DebugSerial.println(F("DOM started"));
  #endif
}

void loop() {
  #if PROGTYPE == SUB
    subLoraAction();
    delay(100);
  #elif PROGTYPE == DOM
    domLoraAction();
    delay(100);
  #endif
}
