// Sample data upload to ARAM. func_800C2808 (0x800C2808) streams a file synchronously in 32 KB chunks through the caller's
// open/read/close callbacks and an ARQ transfer per chunk (completion callback 0x800C29D0 sets the done flag);
// func_800C2A64 (0x800C2A64) is the asynchronous per-frame version driven by a small state machine (open, DVD read,
// wait, ARQ post, wait, finish).
#include <stdint.h>
extern "C" {

typedef int32_t (*OpenFn)(const char *name);
typedef void (*CloseFn)(int32_t h);
typedef int (*ReadFn)(int32_t h, void *buf, uint32_t off, uint32_t len);

void func_800C03A8(const char *fmt, ...);       // trace
void func_800C0DE8(void *buf, uint32_t len);    // cache maintenance for the staging buffer
void func_80089D20(void *addr, uint32_t len);   // DCFlushRange
uint32_t func_800C0D88(void);                   // next ARQ request slot
void func_8009B594(void *req, uint32_t owner, uint32_t type, uint32_t prio, void *src, uint32_t dst, uint32_t len, void *cb);   // ARQPostRequest
int func_80092D90(const char *path, void *fi);  // DVDOpen
int func_800930A0(void *fi, void *buf, uint32_t len, uint32_t off, void *cb, uint32_t prio);   // DVDReadAsyncPrio
void func_80092E58(void *fi);                   // DVDClose
void func_800C2A4C(void);                       // load finished

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define gStaging SDA(0x7C6C)
#define gArqDone SDA(0x7C38)
#define gLoadDone SDA(0x7C20)
#define gArqRequests ((uint8_t *)0x80204534u)
#define gLoadState SDA(0x7C1C)
#define gLoadSize SDA(0x761C)
#define gLoadTotal SDA(0x7618)
#define gLoadBuf SDA(0x7614)
#define gLoadDst SDA(0x7610)
#define gLoadChunk SDA(0x760C)
#define gLoadOff SDA(0x7608)
#define gLoadSrc SDA(0x7604)
#define gLoadAram SDA(0x7600)
#define gLoadLast SDA(0x7C24)
#define gDvdDone SDA(0x7C2C)
#define gArqDone2 SDA(0x7C28)
#define gLoadOwner (*(uint8_t **)(0x802613A0u - 0x7C34))
#define gLoadFile ((void *)0x80204C60u)
#define gLoadPath ((const char *)0x80204B60u)

uint32_t func_800C2808(const char *name, uint32_t aram, uint32_t size, OpenFn open, CloseFn close, ReadFn read) {
    uint32_t state = 0;
    int running = 1;
    int32_t h;
    uint32_t total, chunk, off;
    uint8_t *buf, *src = 0;
    uint32_t dst = 0;

    h = open(name);
    if (h < 0) {
        func_800C03A8((const char *)0x800F951Cu, name);
        return 0;
    }
    total = (size + 0x1F) & ~0x1Fu;
    chunk = 0x8000;
    off = 0;
    buf = (uint8_t *)gStaging;
    do {
        switch (state) {
        case 0: {
            int32_t got;
            if (off + chunk > total) chunk = total - off;
            func_800C0DE8(buf, chunk);
            got = read(h, buf, 0, chunk) ? (int32_t)chunk : -1;
            src = buf;
            dst = aram + off;
            if (got != (int32_t)chunk) {
                func_800C03A8((const char *)0x800F9530u);
                break;
            }
            off += chunk;
            state = 1;
            break;
        }
        case 1:
            gArqDone = 0;
            func_80089D20(src, chunk);
            state = 2;
            func_800C0DE8(src, chunk);
            func_8009B594(gArqRequests + func_800C0D88() * 32, 0, 0, 1, src, dst, chunk, (void *)0x800C29D0u);
            break;
        case 2:
            if (gArqDone) {
                if (total == off) running = 0;
                else state = 0;
            }
            break;
        default:
            func_800C03A8((const char *)0x800F9554u);
            break;
        }
    } while (running);
    close(h);
    gLoadDone = 1;
    return aram;
}

void func_800C29D0(void) {   // ARQ completion
    gArqDone = 1;
}

void func_800C2A64(void) {
    uint32_t s = gLoadState;
    switch (s) {
    case 0:
        if (!func_80092D90(gLoadPath, gLoadFile)) func_800C03A8((const char *)0x800F951Cu, gLoadPath);
        gLoadTotal = (gLoadSize + 0x1F) & ~0x1Fu;
        gLoadBuf = gStaging;
        gLoadDst = SDA(0x7C14);
        gLoadOff = s;
        gLoadChunk = 0x8000;
        gLoadState = 1;
        break;
    case 1: {
        int ok;
        if (gLoadOff + gLoadChunk >= gLoadTotal) {
            gLoadLast = s;
            gLoadChunk = gLoadTotal - gLoadOff;
        }
        func_800C0DE8((void *)gLoadBuf, gLoadChunk);
        ok = func_800930A0(gLoadFile, (void *)gLoadBuf, gLoadChunk, gLoadOff, (void *)0x800C2A34u, 2);
        {
            uint32_t o = gLoadOff;
            gLoadSrc = gLoadBuf;
            gLoadAram = gLoadDst + o;
            if (ok) {
                gLoadState = 2;
                gLoadOff = o + gLoadChunk;
            } else {
                func_800C03A8((const char *)0x800F9570u);
            }
        }
        break;
    }
    case 2:
        if (gDvdDone) {
            gDvdDone = 0;
            gLoadState = 3;
        }
        break;
    case 3:
        func_80089D20((void *)gLoadSrc, gLoadChunk);
        func_800C0DE8((void *)gLoadSrc, gLoadChunk);
        func_8009B594(gArqRequests + func_800C0D88() * 32, 0, 0, 1, (void *)gLoadSrc, gLoadAram, gLoadChunk, (void *)0x800C2A40u);
        gLoadState = 4;
        break;
    case 4:
        if (gArqDone2) {
            gArqDone2 = 0;
            gLoadState = gLoadLast ? 5 : 1;
        }
        break;
    case 5: {
        uint8_t *owner = gLoadOwner;
        gLoadState = 0;
        if (owner) *(uint32_t *)(owner + 4) = gLoadDst;
        else func_800C03A8((const char *)0x800F9598u);
        gLoadOwner = 0;
        func_80092E58(gLoadFile);
        func_800C2A4C();
        break;
    }
    }
}
}
