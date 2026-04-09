#include "sub.h"
#include "configLora.h"

// the max number of chars of a command
#define MAX_LEN 64
#define MAX_OPER_CNT 8

typedef enum {
  MOTOR,
  SERVO,
} OperType;

// struct to store operation
typedef struct {
  OperType type;
  unsigned char pin;  // pin number to operate
  unsigned int val;   // value to operate (LOW or HIGH)
} Oper;

// command process functions: bool process(String dat) -> isvalid
bool processSetCmd(String);
bool processFetchCmd(String);

// SnumOper to Oper
bool parseSO(String, Oper*);

// execute Oper
bool execOper(Oper);

// other
bool isDigitStr(String str);

// Servos
Servo servo0;
Servo servo1;

void subInit() {
  // motors
  pinMode(PINMOTOR0, OUTPUT);
  pinMode(PINMOTOR1, OUTPUT);
  pinMode(PINMOTOR2, OUTPUT);
  pinMode(PINMOTOR3, OUTPUT);
  digitalWrite(PINMOTOR0, LOW);
  digitalWrite(PINMOTOR1, LOW);
  digitalWrite(PINMOTOR2, LOW);
  digitalWrite(PINMOTOR3, LOW);

  // servos
  servo0.attach(PINSERVO0);
  servo1.attach(PINSERVO1);
  servo0.write(0);
  servo1.write(0);
}

void subLoop() {
  if (LoraSerial.available() > 0) {
    String dat = LoraSerial.readStringUntil('\n');
    bool isvalid = true;

    if (dat.length() > MAX_LEN) {
      // greater than max len
      isvalid = false;
    } else {
      switch (dat[0]) {
        case 'P':  // Ping
          if (dat.length() == 1) {
            loraPrintln(F("CP"));
          } else {
            isvalid = false;
          }
          break;
        case 'C':
        case 'E':  // Copy / Error
          // do nothing for now
          break;
        case 'F':  // Fetch
          // (processFetchCmd not implemented yet)
          isvalid = processFetchCmd(dat);
          if (isvalid) {
            loraPrintln("C" + dat);
          }
          break;
        case 'S':  // Set
          // too complex, deserves own function
          isvalid = processSetCmd(dat);
          if (isvalid) {
            loraPrintln("C" + dat);
          }
          break;
        default:  // Invalid
          isvalid = false;
          break;
      }
    }

    if (!isvalid) {
      // Process invalid
      loraPrintln("E" + dat);
    }
  }
}

bool processSetCmd(String dat) {
  int len = dat.length();

  if (len < 4) {
    // too short
    return false;
  }

  /*Sm04,s0444
    0123456789*/
  Oper operlist[MAX_OPER_CNT];
  unsigned short opercnt = 0;
  int lastind = 1;
  for (int i = 1; i <= len; i++) {
    if (dat[i] == ',' || i == len) {
      if (opercnt >= MAX_OPER_CNT) {
        return false;
      }

      Oper oper;
      if (!parseSO(dat.substring(lastind, i), &oper)) {
        return false;
      }
      operlist[opercnt] = oper;
      opercnt++;
      lastind = i + 1;
    }
  }

  // execute multi SnumOper
  for (int i = 0; i < opercnt; i++) {
    if (!execOper(operlist[i])) {
      return false;
    }
  }

  return true;
}

bool processFetchCmd(String dat) {
  return false;
}

bool parseSO(String so, Oper* ret) {
  // returns whether parsing succeeded, writes to *Oper

  if (so.length() < 3) {
    // len check
    return false;
  }

  // process SNum
  switch (so[0]) {
    case 'm':
      // motor
      // this'll break the "dont nest code more than 3 layers" rule but whatever
      ret->type = MOTOR;
      switch (so[1]) {
        case '0':
          ret->pin = PINMOTOR0;
          break;
        case '1':
          ret->pin = PINMOTOR1;
          break;
        case '2':
          ret->pin = PINMOTOR2;
          break;
        case '3':
          ret->pin = PINMOTOR3;
          break;
        default:
          return false;
          break;
      }
      break;
    case 's':
      // servo
      ret->type = SERVO;
      ret->pin = so[1] - '0';
      break;
    default:
      return false;
      break;
  }
  // process val
  String valstr = so.substring(2);
  if (!isDigitStr(valstr)) {
    // not pure int
    return false;
  }
  ret->val = valstr.toInt();

  // check val
  if (ret->type == SERVO && (ret->val < 0 || ret->val > 180)) {
    return false;
  } else if (ret->type == MOTOR && ret->val != 0 && ret->val != 1) {
    return false;
  }

  return true;
}

bool execOper(Oper oper) {
  switch (oper.type) {
    case MOTOR:
      digitalWrite(oper.pin, oper.val);
      break;
    case SERVO:
      switch (oper.pin) {
        case 0:
          servo0.write(oper.val);
          break;
        case 1:
          servo1.write(oper.val);
          DebugSerial.println("servo1.write " + String(oper.val));
          break;
        default:
          return false;
          break;
      }
      break;
    default:
      return false;
      break;
  }
  return true;
}

bool isDigitStr(String str) {
  for (int i = 0; i < str.length(); i++) {
    if (!isDigit(str[i])) {
      return false;
    }
  }
  return true;
}