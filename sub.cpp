#include "sub.h"
#include "configLora.h"

// the max number of SnumOpers in "S" command
#define MAX_DIGIOPER_LEN 8

// struct to store digitalWrite executed operation
typedef struct {
  bool valid;
  unsigned short pin; // pin number to operate
  unsigned short val; // value to operate (LOW or HIGH)
} DigiOper;

// command process functions: bool process(String dat) -> isvalid
bool processSetCmd(String);
bool processFetchCmd(String);

// SnumOper to DigitalOper
DigiOper SOtoDO(char, char, char);


void subLoraAction() {
  if (LoraSerial.available() > 0) {
    String dat = LoraSerial.readStringUntil('\n');
    bool isvalid = true;

    switch (dat[0]) {
      case 'P': // Ping
        if (dat.length() == 1) {
          loraPrintln(F("CP"));
        } else {isvalid = false;}
        break;
      case 'C': case 'E': // Copy / Error
        // do nothing for now
        break;
      case 'F': // Fetch
        // (processFetchCmd not implemented yet)
        isvalid = processFetchCmd(dat);
        if (isvalid) {
          loraPrintln("C" + dat);
        }
        break;
      case 'S': // Set
        // too complex, deserves own function
        isvalid = processSetCmd(dat);
        if (isvalid) {
          loraPrintln("C" + dat);
        }
        break;
      default: // Invalid
        isvalid = false;
        break;
    }

    if (!isvalid) {
      // Process invalid
      loraPrintln("E" + dat);
    }
  }
  return;
}

bool processSetCmd(String dat) {
  int len = dat.length();
  if (len < 4 || len > (MAX_DIGIOPER_LEN * 4)) {
    // no room for even one item or more than 8 items in list
    return false;
  }

  // single SnumOper
  if (len == 4) {
    DigiOper ret = SOtoDO(dat[1], dat[2], dat[3]);
    if (!ret.valid) {
      return false;
    }
    digitalWrite(ret.pin, ret.val);
    return true;
  }

  if (len % 4 != 0) {
    // wrong length
    // note that the last ',' must be omitted so correct len should satisfy (len-1+1) % 4
    return false;
  }
  // multiple SnumOper
  DigiOper dolist[MAX_DIGIOPER_LEN];
  unsigned short solen = len / 4;
  unsigned short docnt = 0;
  for (int i = 1; i < len; i+=4) {
    // the last ',' must be omitted
    if (docnt != solen - 1 && dat[i+3] != ',') {
      return false;
    }
    if (docnt == solen - 1 && dat[i+3] == ',') {
      return false;
    }

    DigiOper ret = SOtoDO(dat[i], dat[i+1], dat[i+2]);
    if (ret.valid) {
      dolist[docnt] = ret;
      docnt++;
    } else {
      return false;
    }
  }

  if (docnt != solen) {
    return false;
  }

  // execute multi SnumOper
  for (int i = 0; i < docnt; i++) {
    digitalWrite(dolist[i].pin, dolist[i].val);
  }
  return true;
}

bool processFetchCmd(String dat) {
  return false;
}

DigiOper SOtoDO(char snum0, char snum1, char oper) {
  DigiOper ret = {false, 0, 0};
  bool snum0valid = false;
  bool snum1valid = false;
  bool opervalid = false;
  // process SNum
  switch (snum0) {
    case 'm':
      snum0valid = true;
      // motor
      // this'll break the "dont nest code more than 3 layers" rule but whatever
      switch (snum1) {
        case '0':
          ret.pin = 6;
          snum1valid = true;
          break;
        case '1':
          ret.pin = 7;
          snum1valid = true;
          break;
        case '2':
          ret.pin = 8;
          snum1valid = true;
          break;
        case '3':
          ret.pin = 9;
          snum1valid = true;
          break;
        default:
          snum1valid = false;
          break;
      }
      break;
    default:
      snum0valid = false;
      break;
  }
  // process val
  switch (oper) {
    case '0':
      ret.val = LOW;
      opervalid = true;
      break;
    case '1':
      ret.val = HIGH;
      opervalid = true;
      break;
    default:
      opervalid = false;
      break;
  }
  if (snum0valid && snum1valid && opervalid) {
    ret.valid = true;
  } else {
    ret.valid = false;
  }
  return ret;
}
