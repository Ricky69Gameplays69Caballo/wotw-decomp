// Dolphin OS OSAlloc.c: OSInitAlloc (0x80089950), OSCreateHeap (0x800899C0).
#include <stdint.h>
extern "C" {

struct Cell { Cell *prev; Cell *next; int32_t size; };
struct HeapDesc { int32_t size; Cell *free; Cell *allocated; };    // size < 0: slot unused

#define HeapArray (*reinterpret_cast<HeapDesc **>(0x802613A0u - 0x79B8u))
#define NumHeaps (*reinterpret_cast<int32_t *>(0x802613A0u - 0x79B4u))
#define ArenaEnd (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79B0u))
#define ArenaStart (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79ACu))
#define __OSCurrHeap (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7EC0u))

void *OSInitAlloc(void *arenaStart, void *arenaEnd, int maxHeaps) {
    uint32_t arraySize;
    int i;
    HeapDesc *hd;

    arraySize = maxHeaps * sizeof(HeapDesc);
    HeapArray = (HeapDesc *)arenaStart;
    NumHeaps = maxHeaps;

    for (i = 0; i < NumHeaps; i++) {
        hd = &HeapArray[i];
        hd->size = -1;
        hd->free = hd->allocated = 0;
    }
    __OSCurrHeap = -1;

    arenaStart = (void *)((uint32_t)((char *)HeapArray + arraySize));
    arenaStart = (void *)(((uint32_t)arenaStart + 31) & ~31);
    ArenaStart = (uint32_t)arenaStart;
    ArenaEnd = (uint32_t)arenaEnd & ~31;
    return arenaStart;
}

int OSCreateHeap(void *start, void *end) {
    int heap;
    HeapDesc *hd;
    Cell *cell;

    start = (void *)(((uint32_t)start + 31) & ~31);
    end = (void *)((uint32_t)end & ~31);

    for (heap = 0; heap < NumHeaps; heap++) {
        hd = &HeapArray[heap];
        if (hd->size < 0) {
            hd->size = (char *)end - (char *)start;
            cell = (Cell *)start;
            cell->prev = 0;
            cell->next = 0;
            cell->size = hd->size;
            hd->free = cell;
            hd->allocated = 0;
            return heap;
        }
    }
    return -1;
}
}
