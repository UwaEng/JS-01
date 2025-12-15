#include "sub.h"

// command process functions: bool F(String dat) -> isvalid
bool processSetCmd(String);
bool processFetchCmd(String);

// special process functions
bool processSnumoper(char, char);

typedef struct {
  char snum;
  char oper;
} SnumOper;

void subLoraAction() {
  if (LoraSerial.available() > 0) {
    String dat = LoraSerial.readStringUntil('\n');
    bool isvalid = true;

    switch (dat[0]) {
      case 'P': // Ping
        if (dat.length() == 1) {
          // and no other chars <=> dat == "P"
          LoraSerial.println(F("CP"));
        } else {isvalid = false;}
        break;
      case 'C': case 'E': // Copy / Error
        // do nothing for now
        break;
      case 'F': // Fetch
        // (processFetchCmd not implemented yet)
        isvalid = processFetchCmd(dat);
        if (isvalid) {
          LoraSerial.println("C" + dat);
        }
        break;
      case 'S': // Set
        // too complex, deserves own function
        isvalid = processSetCmd(dat);
        if (isvalid) {
          LoraSerial.println("C" + dat);
        }
      default: // Invalid
        DebugSerial.println("Received invalid: " + dat);
        LoraSerial.println("E" + dat);
        break;
    }

    if (!isvalid) {
      // Process invalid
      LoraSerial.println("E" + dat);
    }
  }
  return;
}

bool processSetCmd(String dat) {
  int len = dat.length();
  if (len < 3 || len > 25) {
    // no room for even one item or more than 8 items in list
    return false;
  }

  if (len == 3) {
    return processSnumoper(dat[1], dat[2]);
  }

  // i'd like to process these one by one so i can omit the fricking array,
  // but the whole point of allowing list in cmd is to process simultaneiously,
  // but microprocessors can't be that slow, right?
  // i dunno if this is necessary, but whatever.
  SnumOper solist[25];
  int socnt = 0;
  int corrcnt = 0;
  for (int i = 1; i < len; i++) {
    if (isalnum(dat[i]) && (corrcnt == 0 || corrcnt == 1)) {
      corrcnt++;
    } if (dat[i] == ',' && corrcnt == 2) {
      corrcnt = 0;
      socnt++;
    }
  }
  for (int i = 0; i < socnt; i++) {
    bool ok = processSnumoper(solist[i].snum, solist[i].oper);
    if (!ok) {
      return false;
    }
  }
  return true;
}

bool processFetchCmd(String dat) {
  return true;
}

bool processSnumoper(char snum, char oper) {
  switch (snum) {
    case 'm': // motor
      // I know this doesn't obey the "no more than three layers of nesting" rule,
      // but whatever, fuck the damn rules, and this is the most elegant solution i can think of
      switch (oper) {
        case '0':
          digitalWrite(PINMOTOR0, HIGH);
          break;
        case '1':
          digitalWrite(PINMOTOR1, HIGH);
          break;
        case '2':
          digitalWrite(PINMOTOR2, HIGH);
          break;
        case '3':
          digitalWrite(PINMOTOR3, HIGH);
          break;
        default:
          return false;
      }
      break;
    default:
      return false;
  }
}