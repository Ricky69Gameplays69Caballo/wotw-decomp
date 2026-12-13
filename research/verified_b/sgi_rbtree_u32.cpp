// SGI STL _Rb_tree<unsigned, pair<const unsigned, T>> as linked for a 4-byte mapped value (node 0x18 bytes: color +0,
// parent +4, left +8, right +0xC, key +0x10, value +0x14; tree: header +4, node count +8). _M_insert (0x800E4C90:
// allocate from the node allocator 0x800AD198, link left of y when y is the header, or without a forced-right hint
// when x is set or the key is less than y's, keep the header's leftmost / rightmost / root, rebalance with
// 0x800AD6B0), insert_unique (0x800E4DB4: descend, step back with the decrement helper 0x800AD870, return {it, bool})
// and _M_erase (0x800E4ECC). Also a trivial deleting destructor (0x800E4F28), a reset of three words when the
// first is set (0x800E4F50) and a clear of 16 records of 0x44 bytes (first and +0x40 words, 0x800E4F70).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_800AD198(uint32_t n);                          // node allocator allocate
void func_800AD6B0(uint32_t z, uint32_t root_slot);          // _Rb_tree_rebalance
uint32_t func_800AD870(uint32_t it);                         // _Rb_tree_base_iterator decrement (returns node)
void func_800ACF24(uint32_t p, uint32_t n);                  // node allocator deallocate
void func_800C6FC8(uint32_t p);                              // operator delete

static inline uint32_t new_node(uint32_t v) {
    uint32_t z = func_800AD198(0x18);
    if (z + 0x10 != 0) {
        W(z + 0x10) = W(v);
        W(z + 0x14) = W(v + 4);
    }
    return z;
}

uint32_t func_800E4C90(uint32_t ret, uint32_t tree, uint32_t x, uint32_t y, uint32_t v, int right) {
    uint32_t z;
    if (y == W(tree + 4) || (right == 0 && (x != 0 || W(v) < W(y + 0x10)))) {
        z = new_node(v);
        W(y + 8) = z;
        uint32_t h = W(tree + 4);
        if (y == h) {
            W(y + 4) = z;
            W(W(tree + 4) + 0xC) = z;
        } else if (y == W(h + 8)) {
            W(h + 8) = z;
        }
    } else {
        z = new_node(v);
        W(y + 0xC) = z;
        uint32_t h = W(tree + 4);
        if (y == W(h + 0xC))
            W(h + 0xC) = z;
    }
    W(z + 4) = y;
    W(z + 0xC) = 0;
    W(z + 8) = 0;
    func_800AD6B0(z, W(tree + 4) + 4);
    W(tree + 8) = W(tree + 8) + 1;
    W(ret) = z;
    return ret;
}

uint32_t func_800E4DB4(uint32_t ret, uint32_t tree, uint32_t v) {
    uint32_t y = W(tree + 4);
    uint32_t x = W(y + 4);
    int comp = 1;
    while (x) {
        y = x;
        comp = W(v) < W(y + 0x10);
        x = comp ? W(y + 8) : W(y + 0xC);
    }
    uint32_t j = y;
    if (comp) {
        if (y == W(W(tree + 4) + 8)) {
            volatile uint32_t it[1];
            func_800E4C90((uint32_t)it, tree, x, y, v, 0);
            W(ret + 4) = 1;
            W(ret) = it[0];
            return ret;
        }
        j = func_800AD870(y);
    }
    if (W(j + 0x10) < W(v)) {
        volatile uint32_t it[1];
        func_800E4C90((uint32_t)it, tree, x, y, v, 0);
        W(ret + 4) = 1;
        W(ret) = it[0];
    } else {
        W(ret) = j;
        W(ret + 4) = 0;
    }
    return ret;
}

void func_800E4ECC(uint32_t tree, uint32_t x) {
    while (x) {
        func_800E4ECC(tree, W(x + 0xC));
        uint32_t y = W(x + 8);
        if (x)
            func_800ACF24(x, 0x18);
        x = y;
    }
}

void func_800E4F28(uint32_t self, uint32_t flags) {
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800E4F50(uint32_t p) {
    if (W(p + 0x20) == 0)
        return;
    W(p + 0x28) = 0;
    W(p + 0x20) = 0;
    W(p + 0x24) = 0;
}

void func_800E4F70(uint32_t p) {
    for (int i = 0; i < 16; i++) {
        W(p) = 0;
        W(p + 0x40) = 0;
        p += 0x44;
    }
}
}
