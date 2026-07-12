#include "dom.h"

void domInit() { return; }

void domLoop() {
    if (DebugSerial.available() > 0) {
        // input from computer
        // have to use readStringUntil, will receive scrambled text otherwise
        // (via reading char by char). dunno the reason, probs are the chars
        // didn't align
        String dat = DebugSerial.readStringUntil('\n');
        dat.trim();
        loraPrintln(dat);
    } else if (LoraSerial.available() > 0) {
        // input from bot
        String dat = LoraSerial.readStringUntil('\n');

        bool isvalid = true;

        switch (dat[0]) {
        case 'P': // Ping
            if (dat.length() == 1) {
                // and no other chars <=> dat == "P"
                DebugSerial.println(dat);
                loraPrintln(F("CP"));
            } else {
                isvalid = false;
            }
            break;
        case 'C':
        case 'E': // Copy / Error
            DebugSerial.println(dat);
            break;
        default: // Unknown
            isvalid = false;
            break;
        }

        // Process invalid
        if (!isvalid) {
            DebugSerial.println("invalid: " + dat);
            loraPrintln("E" + dat);
        }
    }
    return;
}
