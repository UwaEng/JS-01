#include "dom.h"

void domLoraAction() {
  if (DebugSerial.available() > 0) {
    // input from computer
    String dat = DebugSerial.readStringUntil('\n');

    LoraSerial.println(dat);
  } else if (LoraSerial.available() > 0) {
    // input from bot
    String dat = LoraSerial.readStringUntil('\n');
    bool isvalid = true;

    switch (dat[0]) {
      case 'P': // Ping
        if (dat.length() == 1) {
          // and no other chars <=> dat == "P"
          DebugSerial.println(dat);
          LoraSerial.println(F("CP"));
        } else {isvalid = false;}
        break;
      case 'C': case 'E': // Copy / Error
        DebugSerial.println(dat);
        break;
      default: // Unknown
        isvalid = false;
        break;
    }
    
    // Process invalid
    if (!isvalid) {
      DebugSerial.println("Received invalid: " + dat);
      LoraSerial.println("E" + dat);
    }
  }
  return;
}