#pragma once
// for defining program config options

// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,receive) type, 1 for dom (control,send) type
#define PROGTYPE DOM
// Define team id, for different communication channels.
// DO NOT set to 0, or might end up with null char, which leads to unexpected behavior.
// Also, don't set it too high, addr and group is one byte each, so max is 127,
// any bigger value will lead to overflow.
#define TEAM_ID 1

// Validation checks
#if PROGTYPE != SUB && PROGTYPE != DOM
#error PROGTYPE must be 0 or 1 (SUB or DOM)
#endif
// dunno why, but putting SUB and DOM definitions here gives error
#if TEAM_ID <= 0
#error TEAM_ID must not be 0
#endif
#if TEAM_ID > 127
#error TEAM_ID must not be greater than 127, which leads to overflow
#endif
