// PSR display-list buffer pool. 0x800B2468 allocates the pool (configured size 0x801888CC rounded up to 16 KB, at
// 0x80188680 / size 0x80188674), clears it, rounds the block size (0x80188678) up to 1 KB, splits the pool into
// blocks (count 0x8018867C) described by a cleared table of {used halfword, start, end} records (0x80188690) and
// resets the write cursor (0x80188688) and end (0x80188684). 0x800B25E4 waits for the pending draw token
// (0x8018868C; GX token check 0x800B9AF8, reporting a stall, flushing via 0x800A5824 when the token is the current
// one), then recycles the buffers (0x800B2570), counts the frame (0x80188694) and rewinds the cursor.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define CFG_SIZE W(0x801888CCu)
#define POOL_SIZE W(0x80188674u)
#define BLOCK_SIZE W(0x80188678u)
#define BLOCK_COUNT W(0x8018867Cu)
#define POOL W(0x80188680u)
#define POOL_END W(0x80188684u)
#define CURSOR W(0x80188688u)
#define PENDING H(0x8018868Cu)
#define BLOCKS W(0x80188690u)
#define FRAMES W(0x80188694u)
#define CURRENT_TOKEN H(0x80188874u)

extern "C" {
void *func_800B9E80(uint32_t size, int align, int flags);        // PSR_Malloc
void *func_80082874(void *p, int c, uint32_t n);                // memset
int func_800B9AF8(uint16_t token);
void func_8008A9B4(const char *fmt, ...);                       // OSReport
void func_800A5824(uint16_t token);
void func_800B2570(void);
}

extern "C" void func_800B2468(void) {
    POOL_SIZE = (CFG_SIZE + 0x3FFF) & ~0x3FFFu;
    POOL = (uint32_t)func_800B9E80(POOL_SIZE, 0x20, 0);
    func_80082874((void *)POOL, 0, POOL_SIZE);
    uint32_t bs = (BLOCK_SIZE + 0x3FF) & ~0x3FFu;
    int n = (int)POOL_SIZE / (int)bs;
    CURSOR = POOL;
    POOL_END = POOL + POOL_SIZE;
    BLOCK_SIZE = bs;
    BLOCK_COUNT = n;
    BLOCKS = (uint32_t)func_800B9E80(n * 0xC, 0x20, 0);
    func_80082874((void *)BLOCKS, 0, BLOCK_COUNT * 0xC);
    int count = (int)BLOCK_COUNT;
    uint32_t p = POOL;
    if (count > 0) {
        uint32_t size = BLOCK_SIZE;
        uint32_t e = BLOCKS;
        for (int k = 0; k < count; k++, e += 0xC) {
            W(e + 4) = p;
            H(e) = 0;
            p += size;
            W(e + 8) = p;
        }
    }
}

extern "C" void func_800B25E4(void) {
    if (PENDING == 0)
        return;
    if (func_800B9AF8(PENDING) == 0)
        func_8008A9B4((const char *)0x800F7B44u);
    uint16_t token = PENDING;
    if (token == CURRENT_TOKEN) {
        CURRENT_TOKEN = CURRENT_TOKEN;
        func_800A5824(CURRENT_TOKEN);
    }
    while (func_800B9AF8(token) == 0)
        ;
    func_800B2570();
    FRAMES = FRAMES + 1;
    PENDING = 0;
    CURSOR = POOL;
}
