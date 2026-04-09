#include <Arduino.h>
#include <Servo.h>
#include "lorapins.h"
#include "configLora.h"

// Pin defs for SUB
// Modules
// Motors (pin to relay)
#define PINMOTOR0 6
#define PINMOTOR1 7
#define PINMOTOR2 8
#define PINMOTOR3 9
// Servos
#define PINSERVO0 10
#define PINSERVO1 11

void subInit();
void subLoop();