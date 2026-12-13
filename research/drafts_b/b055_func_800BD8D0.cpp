// UNVERIFIED draft (OUTLINE; control flow + side effects only). func_800BD8D0 (0x800BD8D0, 2464 B): per-frame update of one audio "sound event
// instance" (the sound-cue player used by the CAudio layer).  An instance is a 0x1xx-byte object:
//   +0x04 flags (nonzero: has position/doppler data at +0x180..)   +0x08 sound bank/descriptor   +0x0C..
//   +0x10/+0x14 start args   +0x18 voice-slot object (+0x2C = first voice handle, further handles at +0x2C + 4*n)
//   +0x24 current event entry (entry+0: type, entry+4: sound id, +0x0C/+0x10 pitch limits, +0x1C/+0x20 volume limits)   +0x6C current voice index
//   +0x70 next instance in the chain   +0x94 countdown until the next event (-1: none)   +0x98 per-layer countdowns (up to *(desc+0x97) layers)
//   +0x160/+0x164 volume / pan   +0x170 reverb send   +0x180.. world position   +0x7C,+0x8C,+0xD8,+0xDC,+0x11C,+0x120 volume/pitch multipliers
#include "H_common.h"
extern "C" {

#define STEP_SECONDS_SOURCE U32(0x802613A0u - 0x7630u)     // r13-0x7630 : per-update countdown decrement

void func_800BD8D0(uint32_t inst) {
    uint32_t cur = inst;                                   // r31
    for (;;) {
        int32_t countdown = static_cast<int32_t>(U32(cur + 0x94));
        if (countdown == -1) { /* no timer armed */ return_paths(cur); }
        countdown -= STEP_SECONDS_SOURCE;
        U32(cur + 0x94) = static_cast<uint32_t>(countdown);
        if (countdown > 0) { /* still waiting: only the per-frame parameter smoothing below runs */ break; }

        U32(cur + 0x94) = 0xFFFFFFFFu;                      // timer fired
        const uint32_t entry = U32(cur + 0x24);
        if (U32(entry) == 0) {                              // event type 0: "chain" event -> spawn a child instance and continue with it
            const uint32_t child = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800BD694u)(
                U32(U32(cur + 8) + 0x80), U32(entry + 4), U32(cur + 0x10), U32(cur + 0x14), 0);
            (void)child;
            const uint32_t next = reinterpret_cast<uint32_t (*)(void)>(0x800BF4F8u)();            // allocate the replacement instance
            U32(cur + 0x70) = next;
            U32(next + 0x18) = U32(cur + 0x18);
            cur = next;
            continue;
        }
        // event type != 0: start a voice
        //   if the voice slot object (+0x18) already has a voice (+0x2C) -> keep updating it, else create one with
        //   voice = func_800C316C(bank = *(desc+0x80)+0x18 ..., sound id = entry+4, args = inst+0x14, flags 0, owner = inst)
        //   then: set stereo/3D position (func_800C57C0 with inst+0x180/0x184 when inst+4 != 0), pan (func_800C5710 if inst+0x164 != 0),
        //   volume = inst+0x11C * inst+0x120 (func_800C5634), pitch from the entry's min/max (func_800BEC64 picks a random value between
        //   entry+0x0C and entry+0x10 when they differ), final gain = inst+0x8C * inst+0x7C * inst+0xDC * inst+0xD8 (func_800C5590),
        //   reverb send inst+0x170 (func_800C57BC).  Voice failure (NULL handle) goes to the "drop instance" path at 0x800BE254.
        //   Descriptor type 4 (desc+0x8C == 4) is the multi-layer form: layers' countdowns at inst+0x98 (count = desc+0x97, byte) are decremented together
        //   by the smallest pending value, expired layers restart their entry from desc+0x7C + layer*0x24 (+0x24 = current event) and rearm.
        break;
    }
    // epilogue (0x800BDF1C..): advance bookkeeping counters of the instance (age, loop count) and, when the voice has ended
    // (voice handle invalid), release the instance (func_800BAF00-style recycle) and clear its voice slot.
}
}
