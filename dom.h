#include "configLora.h"
#include "lorapins.h"
#include <Arduino.h>

/*
DOM end is literally a relay between bot and control, (with a few auto
processing like Copy) plug it to the computer and it copies the data from
LoraSerial to DebugSerial which is the computer.

My idea is to further process the data on the computer with high level
programming. (or you can type commands manually)

You can also try to connect buttons to the DOM Arduino, and write your own
program, which acts as a controller without the computer.
*/

void domInit();
void domLoop();