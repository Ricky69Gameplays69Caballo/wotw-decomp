// Dolphin CARD CARDUnlock.c: __CARDUnlock (0x800A29D0), with its inlined helpers CARDSrand/CARDRand, exnor_1st and exnor.
#include <stdint.h>
extern "C" {

uint32_t func_8008E860(void);                                   // OSGetTick
int32_t func_800A290C(void);                                    // DummyLen
int32_t func_800A27C8(int32_t chan, uint32_t address, void *data, int32_t length, int mode);   // ReadArrayUnlock
uint32_t func_800A265C(uint32_t data);                          // bitrev
void func_80089D20(void *addr, uint32_t len);                   // DCFlushRange
void func_80089CF4(void *addr, uint32_t len);                   // DCInvalidateRange
void func_800D0A98(void *task);                                 // DSPAddTask

#define next (*(uint32_t *)(0x802613A0u - 0x7D68u))             // CARDUnlock.c static `next`
#define CardData 0x80187020u                                    // DSP microcode image

static inline uint32_t CARDRand(void) {
    next = next * 1103515245 + 12345;
    return (next / 65536) % 32768;
}

static inline uint32_t exnor_1st(uint32_t data, uint32_t rshift) {
    uint32_t wk;
    uint32_t w = data;
    uint32_t i;
    for (i = 0; i < rshift; i++) {
        wk = ~(w ^ (w >> 7) ^ (w >> 15) ^ (w >> 23));
        w = (w >> 1) | ((wk << 30) & 0x40000000);
    }
    return w;
}

static inline uint32_t exnor(uint32_t data, uint32_t lshift) {
    uint32_t wk;
    uint32_t w = data;
    uint32_t i;
    for (i = 0; i < lshift; i++) {
        wk = ~(w ^ (w << 7) ^ (w << 15) ^ (w << 23));
        w = (w << 1) | ((wk >> 30) & 0x00000002);
    }
    return w;
}

struct DSPTaskInfo {                 // card + 0x30
    uint32_t state;                  // +0x00
    uint32_t priority;               // +0x04
    uint32_t flags;                  // +0x08
    uint32_t iram_mmem_addr;         // +0x0C
    uint32_t iram_length;            // +0x10
    uint32_t iram_addr;              // +0x14
    uint32_t dram_mmem_addr;         // +0x18
    uint32_t dram_length;            // +0x1C
    uint32_t dram_addr;              // +0x20
    uint16_t dsp_init_vector;        // +0x24
    uint16_t dsp_resume_vector;      // +0x26
    void *init_cb;                   // +0x28
    void *res_cb;                    // +0x2C
    void *done_cb;                   // +0x30
    void *req_cb;                    // +0x34
};

struct CARDDecParam {
    uint8_t *inputAddr;              // +0x00
    uint32_t inputLength;            // +0x04
    uint32_t aramAddr;               // +0x08
    uint8_t *outputAddr;             // +0x0C
};

int32_t __CARDUnlock(int32_t chan, uint8_t flashID[12]) {
    uint32_t data;
    int32_t dummy;
    int32_t rlen;
    uint32_t rshift;
    uint32_t wk, wk1;
    uint32_t Ans1;
    uint32_t *dp;
    uint8_t rbuf[64];
    uint32_t para1A, para1B, para2A, para2B;
    uint8_t *card;
    DSPTaskInfo *task;
    CARDDecParam *param;
    uint8_t *input;
    uint8_t *output;
    uint32_t *scramble;

    card = (uint8_t *)(0x801EF950u + chan * 0x110);
    task = (DSPTaskInfo *)(card + 0x30);
    scramble = (uint32_t *)(card + 0x2C);
    param = *(CARDDecParam **)(card + 0x80);                    // card->workArea
    input = (uint8_t *)(((uint32_t)param + sizeof(CARDDecParam) + 31) & ~31u);   // OSRoundUp32B
    output = input + 32;

    next = func_8008E860();                                     // CARDSrand(OSGetTick())
    data = 0x7FEC8000;
    data |= CARDRand();
    data &= 0xFFFFF000;

    dummy = func_800A290C();
    rlen = dummy;
    if (func_800A27C8(chan, data, rbuf, rlen, 0) < 0) return -3;   // CARD_RESULT_NOCARD

    rshift = (uint32_t)(dummy * 8 + 1);
    wk = exnor_1st(data, rshift);
    wk1 = ~(wk ^ (wk >> 7) ^ (wk >> 15) ^ (wk >> 23));
    *scramble = wk | ((wk1 << 31) & 0x80000000);
    *scramble = func_800A265C(*scramble);

    dummy = func_800A290C();
    rlen = 20 + dummy;
    data = 0;
    if (func_800A27C8(chan, data, rbuf, rlen, 1) < 0) return -3;

    dp = (uint32_t *)rbuf;
    para1A = *dp++;
    para1B = *dp++;
    Ans1 = *dp++;
    para2A = *dp++;
    para2B = *dp++;

    para1A = para1A ^ *scramble;
    wk = exnor(*scramble, 32);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    para1B = para1B ^ *scramble;
    wk = exnor(*scramble, 32);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    Ans1 ^= *scramble;
    wk = exnor(*scramble, 32);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    para2A = para2A ^ *scramble;
    wk = exnor(*scramble, 32);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    para2B = para2B ^ *scramble;
    rshift = (uint32_t)(dummy * 8);
    wk = exnor(*scramble, rshift);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    rshift = 32 + 1;
    wk = exnor(*scramble, rshift);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    *(uint32_t *)&input[0] = para2A;
    *(uint32_t *)&input[4] = para2B;

    param->inputAddr = input;
    param->inputLength = 8;
    param->outputAddr = output;
    param->aramAddr = 0;
    func_80089D20(input, 8);
    func_80089CF4(output, 4);
    func_80089D20(param, sizeof(CARDDecParam));

    task->priority = 255;
    task->iram_mmem_addr = CardData - 0x80000000u;              // OSCachedToPhysical(CardData)
    task->iram_length = 0x160;
    task->iram_addr = 0;
    task->dsp_init_vector = 0x10;
    task->init_cb = (void *)0x800A3528u;                        // InitCallback
    task->res_cb = 0;
    task->done_cb = (void *)0x800A3598u;                        // DoneCallback
    task->req_cb = 0;
    func_800D0A98(task);

    dp = (uint32_t *)flashID;
    *dp++ = para1A;
    *dp++ = para1B;
    *dp = Ans1;
    return 0;
}
}
