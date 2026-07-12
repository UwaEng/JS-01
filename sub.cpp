#include "sub.h"
#include "configLora.h"

// the max number of chars of a command
#define MAX_LEN 64
#define MAX_OPER_CNT 8

typedef enum {
    MOTOR,
    MOTORSPEED,
    SERVO,
} OperType;

// struct to store operation
typedef struct {
    OperType type;
    unsigned char num; // number to operate, character
    unsigned int val;  // value to operate, integer
} Oper;

// command process functions: bool process(String dat) -> isvalid
bool processSetCmd(String);
bool processFetchCmd(String);

// SnumOper to Oper
bool parseSO(String, Oper *);

// execute Oper
bool execOper(Oper);

// other
bool isDigitStr(String str);

// Servos
Servo servo_armgrab;
Servo servo_armmove;

void subInit() {
    // motors
    pinMode(PINMOTOR_PROPEL_EN, OUTPUT);
    pinMode(PINMOTOR_PROPEL_IN1, OUTPUT);
    pinMode(PINMOTOR_PROPEL_IN2, OUTPUT);
    pinMode(PINMOTOR_FLOAT_EN, OUTPUT);
    pinMode(PINMOTOR_FLOAT_IN1, OUTPUT);
    pinMode(PINMOTOR_FLOAT_IN2, OUTPUT);
    pinMode(PINMOTOR_FIN_EN, OUTPUT);
    pinMode(PINMOTOR_FIN_IN1, OUTPUT);
    pinMode(PINMOTOR_FIN_IN2, OUTPUT);

    analogWrite(PINMOTOR_PROPEL_EN, 0);
    digitalWrite(PINMOTOR_PROPEL_IN1, LOW);
    digitalWrite(PINMOTOR_PROPEL_IN2, LOW);
    analogWrite(PINMOTOR_FLOAT_EN, 0);
    digitalWrite(PINMOTOR_FLOAT_IN1, LOW);
    digitalWrite(PINMOTOR_FLOAT_IN2, LOW);
    analogWrite(PINMOTOR_FIN_EN, 0);
    digitalWrite(PINMOTOR_FIN_IN1, LOW);
    digitalWrite(PINMOTOR_FIN_IN2, LOW);

    // servos
    servo_armgrab.attach(PINSERVO_ARMGRAB);
    servo_armmove.attach(PINSERVO_ARMMOVE);
    servo_armgrab.write(0);
    servo_armmove.write(0);
}

void subLoop() {
    if (LoraSerial.available() > 0) {
        String dat = LoraSerial.readStringUntil('\n');
        DebugSerial.println("INFO: received: " + dat);
        bool isvalid = true;

        if (dat.length() > MAX_LEN || dat.length() <= 0) {
            // greater than max len or empty
            isvalid = false;
        } else {
            switch (dat[0]) {
            case 'P': // Ping
                if (dat.length() == 1) {
                    loraPrintln(F("CP"));
                } else {
                    isvalid = false;
                }
                break;
            case 'C':
            case 'E': // Copy / Error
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

    /*Smp4,sg444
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

bool processFetchCmd(String dat) { return false; }

bool parseSO(String so, Oper *ret) {
    // returns whether parsing succeeded, writes to *Oper

    if (so.length() < 3) {
        // len check
        return false;
    }

    // process SNum
    switch (so[0]) {
    case 'm':
        // motor
        // this'll break the "dont nest code more than 3 layers" rule but
        // whatever
        ret->type = MOTOR;
        break;
    case 'v':
        // motor speed
        ret->type = MOTORSPEED;
        break;
    case 's':
        // servo
        ret->type = SERVO;
        break;
    default:
        return false;
    }
    ret->num = so[1];

    // process val
    String valstr = so.substring(2);
    if (!isDigitStr(valstr)) {
        // not pure int
        return false;
    }
    ret->val = valstr.toInt();

    // check val
    if (ret->type == SERVO && (ret->val < 0 || ret->val > 180) ||
        (ret->type == MOTOR && ret->val != 0 && ret->val != 1 &&
         ret->val != 2) ||
        (ret->type == MOTORSPEED && (ret->val < 0 || ret->val > 255))) {
        return false;
    }

    return true;
}

bool execOper(Oper oper) {
    DebugSerial.println("INFO: executing oper: type: " + String(oper.type) +
                        ", num: " + char(oper.num) +
                        ", val: " + String(oper.val));
    unsigned char pinen = 0, pinin1 = 0, pinin2 = 0;
    if (oper.type == MOTOR || oper.type == MOTORSPEED) {
        switch (oper.num) {
        case 'p':
            pinen = PINMOTOR_PROPEL_EN;
            pinin1 = PINMOTOR_PROPEL_IN1;
            pinin2 = PINMOTOR_PROPEL_IN2;
            break;
        case 'l':
            pinen = PINMOTOR_FLOAT_EN;
            pinin1 = PINMOTOR_FLOAT_IN1;
            pinin2 = PINMOTOR_FLOAT_IN2;
            break;
        case 'f':
            pinen = PINMOTOR_FIN_EN;
            pinin1 = PINMOTOR_FIN_IN1;
            pinin2 = PINMOTOR_FIN_IN2;
            break;
        default:
            return false;
        }
    }
    switch (oper.type) {
    case MOTOR: {
        unsigned char in1 = LOW, in2 = LOW;
        switch (oper.val) {
        case 0:
            in1 = LOW;
            in2 = LOW;
            break;
        case 1:
            in1 = HIGH;
            in2 = LOW;
            break;
        case 2:
            in1 = LOW;
            in2 = HIGH;
            break;
        default:
            return false;
        }
        digitalWrite(pinin1, in1);
        DebugSerial.println("INFO: digitalWrite " + String(pinin1) + ", " +
                            String(in1));
        digitalWrite(pinin2, in2);
        DebugSerial.println("INFO: digitalWrite " + String(pinin2) + ", " +
                            String(in2));
        break;
    }
    case MOTORSPEED: {
        analogWrite(pinen, oper.val);
        DebugSerial.println("INFO: analogWrite " + String(pinen) + ", " +
                            String(oper.val));
        break;
    }
    case SERVO: {
        switch (oper.num) {
        case 'g':
            servo_armgrab.write(oper.val);
            DebugSerial.println("INFO: servo_armgrab.write " +
                                String(oper.val));
            break;
        case 'm':
            servo_armmove.write(oper.val);
            DebugSerial.println("INFO: servo_armmove.write" + String(oper.val));
            break;
        default:
            return false;
        }
        break;
    }
    default:
        return false;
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
