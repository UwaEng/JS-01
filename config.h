#pragma once
// for defining program config options

// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,receive) type, 1 for dom (control,send) type
#define PROGTYPE DOM
// Define team id, for different communication channels.
// DO NOT set to 0
#define TEAM_ID 1

#if PROGTYPE != SUB && PROGTYPE != DOM
#error PROGTYPE must be 0 or 1 (SUB or DOM)
#endif
// dunno why, but putting SUB and DOM definitions here gives error