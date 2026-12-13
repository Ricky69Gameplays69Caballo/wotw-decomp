// Dolphin SDK arq.c (0x8009B354..0x8009B6EC): the ARAM request queue. Requests {next, owner, type, priority, source,
// dest, length, callback} wait in a high- and a low-priority list; high-priority requests are moved in one DMA,
// low-priority ones in chunks of __ARQChunkSize so they cannot starve the high queue. The AR DMA interrupt
// (__ARQInterruptServiceRoutine) completes the pending request and starts the next. Type 0 = main RAM -> ARAM
// (ARStartDMA(type, source, dest, n)), otherwise ARAM -> main RAM (ARStartDMA(type, dest, source, n)).
#include <stdint.h>

struct ARQRequest {
    ARQRequest *next;
    uint32_t owner;
    uint32_t type;
    uint32_t priority;
    uint32_t source;
    uint32_t dest;
    uint32_t length;
    void (*callback)(ARQRequest *);
};

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define QueueHi (*(ARQRequest *volatile *)(0x802613A0u - 0x7748))
#define QueueTailHi (*(ARQRequest *volatile *)(0x802613A0u - 0x7744))
#define QueueLo (*(ARQRequest *volatile *)(0x802613A0u - 0x7740))
#define QueueTailLo (*(ARQRequest *volatile *)(0x802613A0u - 0x773C))
#define PendingHi (*(ARQRequest *volatile *)(0x802613A0u - 0x7730))
#define PendingLo (*(ARQRequest *volatile *)(0x802613A0u - 0x772C))
#define CallbackHi (*(void (*volatile *)(ARQRequest *))(0x802613A0u - 0x7728))
#define CallbackLo (*(void (*volatile *)(ARQRequest *))(0x802613A0u - 0x7724))
#define ChunkSize SDA(0x7720)
#define ARQInitFlag SDA(0x771C)

extern "C" {
void func_8009B734(uint32_t type, uint32_t mainmem, uint32_t aram, uint32_t length);   // ARStartDMA
void func_80088F94(uint32_t version);                                               // OSRegisterVersion
uint32_t func_8009B6F0(uint32_t cb);                                                // ARRegisterDMACallback
int func_8008B060(void);
int func_8008B088(int level);

static inline void start(ARQRequest *r, uint32_t length) {
    if (r->type == 0)
        func_8009B734(0, r->source, r->dest, length);
    else
        func_8009B734(r->type, r->dest, r->source, length);
}

void func_8009B354(void) {   // __ARQServiceQueueLo
    if (PendingLo == 0 && QueueLo != 0) {
        PendingLo = QueueLo;
        QueueLo = QueueLo->next;
    }
    ARQRequest *r = PendingLo;
    if (r == 0)
        return;
    uint32_t chunk = ChunkSize;
    if (r->length <= chunk) {
        start(r, r->length);
        CallbackLo = PendingLo->callback;
    } else {
        start(r, chunk);
    }
    PendingLo->length -= ChunkSize;
    PendingLo->source += ChunkSize;
    PendingLo->dest += ChunkSize;
}

void func_8009B454(ARQRequest *) {}   // __ARQCallbackHack

static inline void start_hi(void) {
    ARQRequest *r = QueueHi;
    if (r != 0) {
        start(r, r->length);
        CallbackHi = QueueHi->callback;
        PendingHi = QueueHi;
        QueueHi = QueueHi->next;
    }
    if (PendingHi == 0)
        func_8009B354();
}

void func_8009B458(void) {   // __ARQInterruptServiceRoutine
    if (CallbackHi) {
        CallbackHi(PendingHi);
        PendingHi = 0;
        CallbackHi = 0;
    } else if (CallbackLo) {
        CallbackLo(PendingLo);
        PendingLo = 0;
        CallbackLo = 0;
    }
    start_hi();
}

void func_8009B524(void) {   // ARQInit
    if (ARQInitFlag == 1)
        return;
    func_80088F94(SDA(0x7D88));
    QueueLo = 0;
    QueueHi = 0;
    ChunkSize = 0x1000;
    func_8009B6F0(0x8009B458u);
    PendingHi = 0;
    PendingLo = 0;
    CallbackHi = 0;
    CallbackLo = 0;
    ARQInitFlag = 1;
}

void func_8009B594(ARQRequest *req, uint32_t owner, uint32_t type, uint32_t prio, uint32_t source, uint32_t dest,
                   uint32_t length, void (*cb)(ARQRequest *)) {   // ARQPostRequest
    req->next = 0;
    req->owner = owner;
    req->type = type;
    req->source = source;
    req->dest = dest;
    req->length = length;
    req->callback = cb ? cb : (void (*)(ARQRequest *))0x8009B454u;
    int level = func_8008B060();
    if (prio == 0) {
        if (QueueLo)
            QueueTailLo->next = req;
        else
            QueueLo = req;
        QueueTailLo = req;
    } else if (prio == 1) {
        if (QueueHi)
            QueueTailHi->next = req;
        else
            QueueHi = req;
        QueueTailHi = req;
    }
    if (PendingHi == 0 && PendingLo == 0)
        start_hi();
    func_8008B088(level);
}
}
