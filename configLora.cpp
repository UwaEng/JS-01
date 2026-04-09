#include "configLora.h"
#include "lorapins.h"

void loraCheckReturn(int, byte *);
void loraBufClear();
void loraBufClearPrintChar();
void critErrorAct();
void loraTryHandshake();
void loraReset();
void loraConfigMode();

void loraConfig() {
  loraConfigMode();
  loraTryHandshake();
  loraReset();

  // This code is really shitty,
  // but yeah, run time efficiency is no.1 in embedded systems
  // goddamn lora api, how much do you need to preserve?
  const byte buf[] = {
    0x80, 0x04, 0x1E,                                                    //cmd, 0x80 write local success, return if error
    LORA_BAUDRATE,                                                       //0x04
    LORA_SERIALARGS,                                                     //0x05
    LORA_TRANSARGS,                                                      //0x06
    LORA_WORKMODE,                                                       //0x07
    0x05, 0x03, 0xE8,                                                    //0x08 to 0x09, preserved
    LORA_MAINORFOLLOW,                                                   //0x0A
    80, 75, 85, 83, 85, 119, 97, 98, 111, 116, 83, 117, 88, 89, 73, 79,  // AES key, set to anything you like
    0x7C, 0x7C, 0x7C, 0x7C, 0x7C, 0x05,                                  //0x0C to 0x0D, preserved
    LORA_PACKSIZE,                                                       //0x0E
    0x00, 0x23, 0x00, 0x00, 0x00, 0x3C, 0x3C,                            //0x0F to 0x13, preserved
    LORA_SLEEPTIME,                                                      //0x14
    0x0A, 0x19,                                                          //0x15 to 0x16, preserved
    0x00, 0x80,                                                          //0x17, default, which is enable wireless wake code
    LORA_LOCGROUP,                                                       //0x18
    LORA_LOCADDR,                                                        //0x19
    LORA_TARGGROUP,                                                      //0x1A
    LORA_TARGADDR,                                                       //0x1B
    0x00, 0x00, 0x00, 0x00, 0x17, 0x02                                   //0x1C to 0x21, related to relay mode
  };
  LoraSerial.write(buf, 61);
  DebugSerial.println(F("INFO: sending config cmd"));
  DebugSerial.print(F("\tres: "));

  delay(100);

  const byte corrbuf[] = { 0x80, 0x04, 0x1E };
  loraCheckReturn(3, corrbuf);
  DebugSerial.println();
  DebugSerial.println(F("INFO: lora config success"));
}

void loraTryHandshake() {
  byte handshakemsg[] = { 0, 0, 1 };
  LoraSerial.write(handshakemsg, 3);
  DebugSerial.println(F("INFO: sending handshake, note that the program will wait forever"));
  DebugSerial.print(F("\tres: "));

  delay(100);

  loraCheckReturn(3, handshakemsg);
  DebugSerial.println();
  DebugSerial.println(F("INFO: handshake success"));
}

void loraReset() {
  byte resetmsg[] = { 0x80, 0x23, 0x01 };
  LoraSerial.write(resetmsg, 3);
  DebugSerial.println(F("INFO: sending reset cmd"));
  DebugSerial.print(F("\tres: "));
  delay(140);

  const byte corrbuf[] = { 13, 10, 79, 75, 13, 10 };
  loraCheckReturn(6, corrbuf);

  DebugSerial.println();
  DebugSerial.println(F("INFO: reset success"));
  loraBufClear();
}

void loraCheckReturn(int corrlenn, byte *corrbuf) {
  int corrlen = corrlenn - 1;
  int cnt = 0;
  int correctcnt = 0;
  while (true) {
    if (LoraSerial.available() > 0) {
      byte ret = LoraSerial.read();
      DebugSerial.print(ret);
      DebugSerial.print(", ");

      if (correctcnt >= corrlen) {
        break;
      }
      if (ret == corrbuf[cnt]) {
        correctcnt++;
      } else {
        // Unknown return value
        DebugSerial.print(F("(wrong byte)"));
        critErrorAct();
      }
      cnt++;
    }
  }
  loraBufClear();
  return;
}

void loraPrintln(String dat) {
  // and don't ask me why sending to LOCADDR results in sending to other end
  LoraSerial.write(LORA_LOCGROUP);
  LoraSerial.write(LORA_LOCADDR);
  LoraSerial.write(LORA_CHANNEL);
  // fucking arduino builtin println give you \r\n, cuz of course, who doesn't use windows nowadays
  // a mystery char shows up and i fucking debugged for an hour, and finally found \r
  // fuck you arduino, fuck you bill gates for using CRLF and ruining the documents
  // so dont use println for my protocol, add \n manually.
  LoraSerial.print(dat + '\n');
  delay(100);
}

void loraConfigMode() {
  digitalWrite(PINMD0, LOW);
  digitalWrite(PINMD1, LOW);
  delay(120);
  DebugSerial.println(F("INFO: lora entered config mode"));
}

void loraWorkMode() {
  digitalWrite(PINMD0, HIGH);
  digitalWrite(PINMD1, LOW);
  delay(120);
  DebugSerial.println(F("INFO: lora entered work mode"));
}

void loraBufClear() {
  while (LoraSerial.read() >= 0) {}
}
void loraBufClearPrintChar() {
  while (LoraSerial.available() > 0) {
    DebugSerial.print((char)LoraSerial.read());
  }
}

void critErrorAct() {
  DebugSerial.println();
  DebugSerial.println(F("ERROR: met CRITICAL ERROR, entered loop"));
  while (true) { delay(1000); }
}
