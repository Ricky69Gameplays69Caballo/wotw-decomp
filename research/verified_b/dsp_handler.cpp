// Dolphin dsp_task.c: __DSPHandler (0x800D0C60), the DSP interrupt handler. Acknowledges the DSP interrupt, reads the mail
// the DSP task kernel sent and runs the task state machine: INIT / RESUME callbacks, YIELD (switch to the pending rude task,
// the next task or back to the first one), DONE (done callback, switch task and unlink the finished one), SYNC (request
// callback). Task: +0 state, +8 flags, +0x28 init, +0x2C resume, +0x30 done, +0x34 request callbacks, +0x38 next, +0x3C prev.
#include <stdint.h>
extern "C" {

void func_8008A560(void *ctx);                // OSClearContext
void func_8008A398(void *ctx);                // OSSetCurrentContext
uint32_t func_800D0990(void);                 // DSPCheckMailFromDSP
uint32_t func_800D09A0(void);                 // DSPReadMailFromDSP
uint32_t func_800D0980(void);                 // DSPCheckMailToDSP
void func_800D09B8(uint32_t mail);            // DSPSendMailToDSP
void func_800D1084(uint8_t *cur, uint8_t *next);   // __DSP_exec_task
void func_800D1450(uint8_t *task);            // __DSP_remove_task

typedef void (*TaskCb)(uint8_t *task);
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define P(p, off) (*(uint8_t **)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define SDAP(off) (*(uint8_t **)(0x802613A0u - (off)))
#define CUR SDAP(0x74C0)
#define FIRST SDAP(0x74C4)
#define LAST SDAP(0x74C8)
#define RUDE SDAP(0x74D0)
#define RUDE_PENDING SDA(0x74D4)
#define DSPCR (*(volatile uint16_t *)0xCC00500Au)

static inline void send(uint32_t mail) {
    func_800D09B8(mail);
    while (func_800D0980()) {}
}

static inline void call(uint8_t *task, uint32_t off) {
    TaskCb cb = (TaskCb)W(task, off);
    if (cb) cb(task);
}

void func_800D0C60(int irq, void *context) {
    uint8_t ctx[0x2D8];
    uint32_t mail;
    uint8_t *task;

    DSPCR = (DSPCR & ~0x28) | 0x80;
    func_8008A560(ctx);
    func_8008A398(ctx);
    while (!func_800D0990()) {}
    mail = func_800D09A0();
    task = CUR;
    if ((W(task, 8) & 2) && mail == 0xDCD10002u) mail = 0xDCD10003u;
    switch ((int32_t)mail) {
    case (int32_t)0xDCD10000u:
        W(task, 0) = 1;
        call(CUR, 0x28);
        break;
    case (int32_t)0xDCD10001u:
        W(task, 0) = 1;
        call(CUR, 0x2C);
        break;
    case (int32_t)0xDCD10002u:
        if (RUDE_PENDING) {
            if (task == RUDE) {
                send(0xCDD10003u);
                task = CUR;
                RUDE = 0;
                RUDE_PENDING = 0;
                call(task, 0x2C);
            } else {
                send(0xCDD10001u);
                func_800D1084(CUR, RUDE);
                W(CUR, 0) = 2;
                RUDE_PENDING = 0;
                CUR = RUDE;
                RUDE = 0;
            }
        } else if (!P(task, 0x38)) {
            if (task == FIRST) {
                send(0xCDD10003u);
                call(CUR, 0x2C);
            } else {
                send(0xCDD10001u);
                func_800D1084(CUR, FIRST);
                W(CUR, 0) = 2;
                CUR = FIRST;
            }
        } else {
            send(0xCDD10001u);
            func_800D1084(CUR, P(CUR, 0x38));
            W(CUR, 0) = 2;
            CUR = P(CUR, 0x38);
        }
        break;
    case (int32_t)0xDCD10003u:
        if (RUDE_PENDING) {
            call(task, 0x30);
            send(0xCDD10001u);
            func_800D1084(0, RUDE);
            func_800D1450(CUR);
            RUDE_PENDING = 0;
            CUR = RUDE;
            RUDE = 0;
        } else if (!P(task, 0x38)) {
            if (task == FIRST) {
                call(task, 0x30);
                send(0xCDD10002u);
                W(CUR, 0) = 3;
                func_800D1450(CUR);
            } else {
                call(task, 0x30);
                send(0xCDD10001u);
                W(CUR, 0) = 3;
                func_800D1084(0, FIRST);
                CUR = FIRST;
                func_800D1450(LAST);
            }
        } else {
            call(task, 0x30);
            send(0xCDD10001u);
            W(CUR, 0) = 3;
            func_800D1084(0, P(CUR, 0x38));
            CUR = P(CUR, 0x38);
            func_800D1450(P(CUR, 0x3C));
        }
        break;
    case (int32_t)0xDCD10004u:
        call(task, 0x34);
        break;
    }
    func_8008A560(ctx);
    func_8008A398(context);
}
}
