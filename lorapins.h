#pragma once
#include <SoftwareSerial.h>

/*
This file contains definitions for pins for lora, which is shared by both SUB
and DOM. You can use different pin numbers for lora for SUB and DOM, but for
simplicity's sake, keep this. (write different macros if you want, im done with
preprocessing fuck you ugly preprocessing syntax)

I know, it's not so elegant, but this design has historical reasons (the true
situation is it works and i'm too lazy to modify this shit)

Also, both sub and dom programs need to include this, since the serials are
defined here.
*/

// General
#define PINLED LED_BUILTIN
#define DebugSerial Serial

// Lora
#define PINLORARX 2
#define PINLORATX 3
#define PINMD0 12
#define PINMD1 4
extern SoftwareSerial LoraSerial;
