// for defining program config options

// Change PROGTYPE macro to define which type is this program
// 0 for sub (bot,receive) type, 1 for dom (control,send) type
#define SUB 0
#define DOM 1
#define PROGTYPE SUB
// Define team id, for different communication channels
#define TEAM_ID 0

#if PROGTYPE != SUB && PROGTYPE != DOM
#error PROGTYPE must be 0 or 1 (SUB or DOM)
#endif