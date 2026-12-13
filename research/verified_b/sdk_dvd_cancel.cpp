// Dolphin SDK dvd.c: DVDCancel (0x8009583C: asynchronous cancel, then sleep on the DVD thread queue until the block
// is idle, cancelled or an un-cancellable internal command) and __DVDPrepareResetAsync (0x80095A0C: drops the
// waiting queue, pauses the state machine, cancels every queued block and the executing one, then resumes).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define executing SDA(0x78E0)
#define PauseFlag SDA(0x78D4)
#define PausingFlag SDA(0x78D0)
#define Canceling SDA(0x78C0)
#define CancelCallback SDA(0x78BC)
#define BLK(b, off) (*(volatile uint32_t *)((uint32_t)(b) + (off)))

typedef void (*DVDCallback)(int result, void *block);

extern "C" {
int func_8008B060(void);
int func_8008B088(int level);
int func_800955C0(void *b, uint32_t cb);   // DVDCancelAsync
void func_8008DDC0(uint32_t queue);        // OSSleepThread
void func_80095B60(void);                  // __DVDClearWaitingQueue
void *func_80095C00(void);                 // __DVDPopWaitingQueue
void func_80094310(void);                  // stateReady

int func_8009583C(void *b) {   // DVDCancel
    if (func_800955C0(b, 0x800958E8u) == 0)
        return -1;
    int level = func_8008B060();
    for (;;) {
        int s = (int)BLK(b, 0xC);
        if ((uint32_t)(s + 1) <= 1 || s == 10)
            break;
        if (s == 3) {
            uint32_t cmd = BLK(b, 8);
            if (cmd - 4 <= 1 || cmd == 0xD || cmd == 0xF)
                break;
        }
        func_8008DDC0(0x80259AB8u);
    }
    func_8008B088(level);
    return 0;
}

void func_80095A0C(DVDCallback cb) {   // __DVDPrepareResetAsync
    int level = func_8008B060();
    func_80095B60();
    if (Canceling != 0) {
        CancelCallback = (uint32_t)cb;
    } else {
        if (executing != 0)
            BLK(executing, 0x28) = 0;
        int l2 = func_8008B060();
        int l3 = func_8008B060();
        PauseFlag = 1;
        if (executing == 0)
            PausingFlag = 1;
        func_8008B088(l3);
        void *b;
        while ((b = func_80095C00()) != 0)
            func_800955C0(b, 0);
        if (executing != 0)
            func_800955C0((void *)executing, (uint32_t)cb);
        else if (cb)
            cb(0, 0);
        int l4 = func_8008B060();
        PauseFlag = 0;
        if (PausingFlag != 0) {
            PausingFlag = 0;
            func_80094310();
        }
        func_8008B088(l4);
        func_8008B088(l2);
    }
    func_8008B088(level);
}
}
