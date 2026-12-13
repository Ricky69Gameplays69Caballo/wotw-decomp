// SGI STL node allocator: __default_alloc_template::_S_chunk_alloc (0x800ACFA8). Carves nobjs objects of size
// bytes from the pool (_S_start_free / _S_end_free / _S_heap_size in the small-data area), shrinking nobjs when
// only some fit; otherwise it returns the leftover to its free list (16 lists of 8-byte classes at 0x80188344),
// refills the pool from malloc (0x800C6F38) with twice the request plus a growing slack, and on failure borrows a
// larger free block before retrying. The tail recursion of the original source is a loop here.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define START_FREE W(0x802613A0u - 0x7CC8)
#define END_FREE W(0x802613A0u - 0x7CC4)
#define HEAP_SIZE W(0x802613A0u - 0x7CC0)
#define FREE_LIST 0x80188344u
#define MAX_BYTES 0x80
#define ALIGN 8
#define FREELIST_INDEX(bytes) (((bytes) - 1) >> 3)

extern "C" void *func_800C6F38(uint32_t size);                 // malloc

extern "C" uint32_t func_800ACFA8(uint32_t size, int *nobjs) {
    for (;;) {
        uint32_t total = size * *nobjs;
        uint32_t left = END_FREE - START_FREE;
        if (left >= total) {
            uint32_t result = START_FREE;
            START_FREE = result + total;
            return result;
        }
        if (left >= size) {
            *nobjs = left / size;
            total = size * *nobjs;
            uint32_t result = START_FREE;
            START_FREE = result + total;
            return result;
        }
        uint32_t get = 2 * total + (((HEAP_SIZE >> 4) + 7) & ~7u);
        if (left != 0) {
            uint32_t list = FREE_LIST + FREELIST_INDEX(left) * 4;
            W(START_FREE) = W(list);
            W(list) = START_FREE;
        }
        START_FREE = (uint32_t)func_800C6F38(get);
        if (START_FREE == 0) {
            uint32_t i;
            for (i = size; i <= MAX_BYTES; i += ALIGN) {
                uint32_t list = FREE_LIST + FREELIST_INDEX(i) * 4;
                uint32_t p = W(list);
                if (p != 0) {
                    uint32_t next = W(p);
                    END_FREE = p + i;
                    W(list) = next;
                    START_FREE = p;
                    break;
                }
            }
            if (i <= MAX_BYTES)
                continue;
            END_FREE = 0;
            START_FREE = (uint32_t)func_800C6F38(get);
        }
        HEAP_SIZE = HEAP_SIZE + get;
        END_FREE = START_FREE + get;
    }
}
