#include "configLora.h"
#include "lorapins.h"
#include <Arduino.h>
#include <Servo.h>

// Pin defs for SUB
// Modules
// Motors (pin to l298n)
// 推进
#define PINMOTOR_PROPEL_EN 6
#define PINMOTOR_PROPEL_IN1 7
#define PINMOTOR_PROPEL_IN2 8
// 沉浮
#define PINMOTOR_FLOAT_EN 5
#define PINMOTOR_FLOAT_IN1 A0
#define PINMOTOR_FLOAT_IN2 A1
// 垂尾
#define PINMOTOR_FIN_EN 11
#define PINMOTOR_FIN_IN1 9
#define PINMOTOR_FIN_IN2 10
// Servos
#define PINSERVO_ARMGRAB A2
#define PINSERVO_ARMMOVE A3

void subInit();
void subLoop();
