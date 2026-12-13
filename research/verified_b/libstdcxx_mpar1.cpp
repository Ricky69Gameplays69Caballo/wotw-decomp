// libstdc++ (GCC 2.95) __match_parallel (0x800E5B34, and its identical second instantiation 0x800E67F8): match the input of an istreambuf_iterator pair {streambuf* +0,
// char +4, eof +5, valid +6} against n strings (SGI string records of 0x10 bytes) at once. Each pass compares the
// current character with position pos of every still-possible name; a name whose last character matched is recorded
// in res[length] and, when it is the last candidate standing, consumed and returned; a mismatch drops the name and,
// when none are left, returns res[pos]. Unconsumed input ends the scan with res[pos] (default: the list end). The
// buffer peek refreshes the cached character through the get area (count +4 at the record W(sb)) or the virtual
// underflow (thunk vtable +0xD0, slot +0x40); the advance decrements the count and +0x14, bumps the get pointer, or
// calls the virtual uflow (slot +0x48). The longest-name scan at the start only touches the stack.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {

static inline void load(uint32_t it, uint32_t sb) {
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    B(it + 6) = 1;
    B(it + 4) = (uint8_t)c;
    B(it + 5) = c == -1;
}

static inline void peek(uint32_t it) {
    uint32_t sb = W(it);
    if (sb != 0 && B(it + 6) == 0)
        load(it, sb);
}

static inline void bump(uint32_t it) {
    uint32_t sb = W(it);
    uint32_t g = W(sb);
    int32_t n = (int32_t)W(g + 4);
    if (n > 0) {
        W(g + 4) = (uint32_t)(n - 1);
        W(g + 0x14) = W(g + 0x14) - 1;
        W(g) = W(g) + 1;
    } else {
        uint32_t vt = W(sb + 0xD0);
        ((VFn0)W(vt + 0x4C))(sb + SH(vt + 0x48));
    }
}

static inline uint32_t match_parallel(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end) {
    int32_t n = (int32_t)(names_end - names) >> 4;
    uint32_t cand[64], res[64];
    for (int i = 0; i < 64; i++) {
        cand[i] = 1;
        res[i] = names_end;
    }
    int32_t left = n;
    int32_t pos = 0;
    for (;;) {
        peek(beg);
        peek(end);
        if (B(beg + 5) == B(end + 5))
            return res[pos];
        for (int32_t i = 0; i < n; i++) {
            if (cand[i] == 0)
                continue;
            uint32_t s = names + i * 16;
            if (B(beg + 6) == 0)
                load(beg, W(beg));
            uint32_t sp = W(s);
            if (B(beg + 4) == B(sp + pos)) {
                int32_t len = (int32_t)(W(s + 4) - sp);
                if (pos == len - 1) {
                    cand[i] = 0;
                    res[len] = s;
                    if (--left == 0) {
                        bump(beg);
                        B(beg + 6) = 0;
                        return s;
                    }
                }
            } else {
                cand[i] = 0;
                if (--left == 0)
                    return res[pos];
            }
        }
        bump(beg);
        B(beg + 6) = 0;
        pos++;
    }
}

uint32_t func_800E5B34(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end) {
    return match_parallel(beg, end, names, names_end);
}

uint32_t func_800E67F8(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end) {
    return match_parallel(beg, end, names, names_end);
}
}
