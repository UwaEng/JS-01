// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,recieve) type, 1 for dom (control,send) type
#define PROGTYPE 0

/*
#if PROGTYPE == 0
  #include "sub.h"
#elif PROGTYPE == 1
  #include "dom.h"
#else
  #error PROGTYPE must be 0 or 1
#endif
*/

#include "configLora.h"

extern SoftwareSerial LoraSerial;

void setup() {
  // Init Lora
  // Setup
  pinMode(PINMD0, OUTPUT);
  pinMode(PINMD1, OUTPUT);
  LoraSerial.begin(9600);
  DebugSerial.begin(9600);
  DebugSerial.println();

  // Config Lora
  loraConfig();

  // Lora enter work mode
  loraWorkMode();

  // Use LED to indicate success
  DebugSerial.println("INFO: Lora module setup complete");
}

void loop() {
  /*
  #if PROGTYPE == 0
    // sub
    DebugSerial.println("INFO: this program is compiled in sub mode");
    listenTest();
  #elif PROGTYPE == 1
    // dom
    DebugSerial.println("INFO: this program is compiled in dom mode");
    sendTest();
  #else
    #error PROGTYPE must be 0 or 1
  #endif
  */
}
