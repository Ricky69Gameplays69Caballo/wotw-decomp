// UNVERIFIED draft. func_800CA394 (0x800CA394, 372 B): voice allocation of the audio mixer (AXAcquireVoice-style).
#include "H_common.h"
extern "C" {

struct AXVoiceRec {                // ~0x148 bytes
    AXVoiceRec *next;              // +0x00 next in list
    AXVoiceRec *prev;              // +0x04
    uint32_t pad8;
    uint32_t priority;             // +0x0C
    void   (*drop_callback)(AXVoiceRec *);   // +0x10 called when the voice is stolen
    uint32_t user;                 // +0x14
    uint8_t  pad18[8];
    uint32_t stolen_flag;          // +0x20
    uint8_t  pad24[0x122];
    uint16_t state;                // +0x146 (1 = playing)
};
// Voice manager at 0x80229E90:  +0 free list head,  +4[priority]: head of the in-use list for each priority 1..31,  +0x84[priority]: tail pointers.
static uint32_t *mgr() { return reinterpret_cast<uint32_t *>(0x80229E90u); }

// ---- func_800CA394(priority = r3, drop_callback = r4, user = r5) : returns a voice or NULL
AXVoiceRec *func_800CA394(uint32_t priority, void (*drop_callback)(AXVoiceRec *), uint32_t user) {
    uint32_t *m = mgr();
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();                // OSDisableInterrupts
    AXVoiceRec *voice = reinterpret_cast<AXVoiceRec *>(m[0]);                                 // pop the free list
    if (voice != nullptr) m[0] = voice->next ? reinterpret_cast<uint32_t>(voice->next) : 0;
    if (voice == nullptr) {                                                                   // none free: steal from a lower priority list (priority-1 down to 1)
        for (uint32_t p = priority - 1; p >= 1 && priority > 1; --p) {
            AXVoiceRec *head = reinterpret_cast<AXVoiceRec *>(m[1 + (p - 1)]);                // list head for priority p
            AXVoiceRec *stolen = nullptr;
            if (head != nullptr) {
                AXVoiceRec *tail = reinterpret_cast<AXVoiceRec *>(m[0x21 + (p - 1)]);
                if (head == tail) { m[0x21 + (p - 1)] = 0; stolen = head; m[1 + (p - 1)] = 0; }          // single entry
                else if (tail != nullptr) { stolen = tail; m[0x21 + (p - 1)] = reinterpret_cast<uint32_t>(tail->prev); tail->prev->next = nullptr; }
            }
            if (stolen != nullptr) {
                voice = stolen;
                if (voice->state == 1) voice->stolen_flag = 1;                                // tell the owner it lost the voice
                if (voice->drop_callback != nullptr) voice->drop_callback(voice);
                break;
            }
            if (p == 1) break;
        }
    }
    if (voice != nullptr) {                                                                   // insert at the head of this priority's list
        voice->next = reinterpret_cast<AXVoiceRec *>(m[priority]);
        voice->prev = nullptr;
        if (voice->next != nullptr) { reinterpret_cast<AXVoiceRec *>(m[priority])->prev = voice; m[priority] = reinterpret_cast<uint32_t>(voice); }
        else { m[0x21 + priority - 0] = reinterpret_cast<uint32_t>(voice); m[priority] = reinterpret_cast<uint32_t>(voice); }
        voice->priority = priority;
        voice->drop_callback = drop_callback;
        voice->user = user;
        reinterpret_cast<void (*)(AXVoiceRec *)>(0x800CC820u)(voice);                         // reset the voice's DSP parameter block
    }
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);                                    // OSRestoreInterrupts
    return voice;
}
}
