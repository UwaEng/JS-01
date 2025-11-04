#include "configLora.h"

void loraCheckReturn(int, byte*);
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
    0x80, 0x04, 0x1E, //cmd, 0x80 write local success, return if error
    LORA_BAUDRATE,    //0x04
    LORA_SERIALARGS,  //0x05
    LORA_TRANSARGS,   //0x06
    LORA_WORKMODE,    //0x07
    0x05,0x03,0xE8,   //0x08 to 0x09, preserved
    LORA_MAINORFOLLOW,//0x0A
    0x77, 0x77, 0x77, 0x2E, 0x61, 0x73, 0x68, 0x69, 0x6E, 0x69, 0x6E, 0x67, 0x2E, 0x63, 0x6F, 0x6D, //0x0B, default, AES key
    0x7C,0x7C,0x7C,0x7C,0x7C,0x05, //0x0C to 0x0D, preserved
    LORA_PACKSIZE,    //0x0E
    0x00,0x23,0x00,0x00,0x00,0x3C,0x3C, //0x0F to 0x13, preserved
    LORA_SLEEPTIME,   //0x14
    0x0A,0x19,        //0x15 to 0x16, preserved
    0x00, 0x80,       //0x17, default, which is enable wireless wake code
    LORA_LOCGROUP,    //0x18
    LORA_LOCADDR,     //0x19
    LORA_TARGGROUP,   //0x1A
    LORA_TARGADDR,    //0x1B
    0x00,0x00,0x00,0x00,0x17,0x02 //0x1C to 0x21, related to relay mode
  };
  LoraSerial.write(buf, 61);
  DebugSerial.print("INFO: sending config cmd\n\tres: ");

  delay(100);

  const byte corrbuf[] = {0x80, 0x04, 0x1E};
  loraCheckReturn(3, corrbuf);
  DebugSerial.println();
  DebugSerial.println("INFO: lora config success");
}

void loraTryHandshake() {
  // return true for success, false for error
  // but it'll show up in debug anyway
  byte handshakemsg[] = {0, 0, 1};
  LoraSerial.write(handshakemsg, 3);
  DebugSerial.print("INFO: sending handshake, note that the program will wait forever\n\tres: ");

  delay(100);

  loraCheckReturn(3, handshakemsg);
  DebugSerial.println();
  DebugSerial.println("INFO: handshake success");
}

void loraReset() {
  byte resetmsg[] = {0x80, 0x23, 0x01};
  LoraSerial.write(resetmsg, 3);
  DebugSerial.print("INFO: sending reset cmd\n\tres: ");
  delay(140);

  const byte corrbuf[] = {13, 10, 79, 75, 13, 10};
  loraCheckReturn(6, corrbuf);

  DebugSerial.println();
  DebugSerial.println("INFO: reset success");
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
        DebugSerial.print("(wrong byte)");
        critErrorAct();
      }
      cnt++;
    }
  }
  loraBufClear();
  return;
}

void loraConfigMode() {
  digitalWrite(PINMD0, LOW);
  digitalWrite(PINMD1, LOW);
  delay(120);
  DebugSerial.println("INFO: lora entered config mode");
}

void loraWorkMode() {
  digitalWrite(PINMD0, HIGH);
  digitalWrite(PINMD1, LOW);
  delay(120);
  DebugSerial.println("INFO: lora entered work mode");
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
  DebugSerial.println("ERROR: met CRITICAL ERROR, entered loop");
  while (true) { delay(1000); }
}
