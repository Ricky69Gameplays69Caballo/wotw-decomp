#include "types.h"

extern "C" {
u32 func_800b1b00(void *model, void *buf, u32 mode);
u32 func_800b1ec4(void *buf);

void ResetTextures__10CKitchenSEb(void *this_ptr, u8 flag) {
    u8 *k = (u8 *)this_ptr;
    for (u32 i = 0; i <= 2; i++) {
        bool do_reset = false;
        if (!flag) {
            do_reset = true;
        } else {
            if (i == 2) {
                if (*(u16 *)(k + 0xD6) == 0x6000) {
                    do_reset = true;
                }
            } else {
                if (*(u16 *)(k + 0xD2 + (i * 2)) == 0x5000) {
                    do_reset = true;
                }
            }
        }
        if (do_reset) {
            void *tex = *(void **)(k + 0x1C + (i * 4));
            u8 stack_buf[0x40];
            func_800b1b00(tex, stack_buf, 4);
            while (func_800b1ec4(stack_buf) != 0) {
                u32 count = *(u32 *)(stack_buf + 0x34);
                u16 *p10 = *(u16 **)(stack_buf + 0x38);
                u16 *p_val = (u16 *)(k + 0xD2 + (i * 2));
                for (u32 n = 0; n < count; n++) {
                    p10[1] += (*p_val) >> 1;
                    p10 += 2;
                }
            }
            *(u16 *)(k + 0xD2 + (i * 2)) = 0;
        }
    }

    if (!flag || *(u16 *)(k + 0xD8) == 0x3000) {
        u8 *glob = *(u8 **)0x801A5B44;
        u8 *base_model = *(u8 **)(glob + 0x1E8);
        void *model = base_model + ((u32)k[0x18] * 0x9C);
        u8 stack_buf[0x40];
        func_800b1b00(model, stack_buf, 4);
        while (func_800b1ec4(stack_buf) != 0) {
            u32 count = *(u32 *)(stack_buf + 0x34);
            u16 *p10 = *(u16 **)(stack_buf + 0x38);
            u16 val = *(u16 *)(k + 0xD8);
            for (u32 n = 0; n < count; n++) {
                p10[1] += val >> 1;
                p10 += 2;
            }
        }
        *(u16 *)(k + 0xD8) = 0;
    }

    if (!flag) {
        void *tex2 = *(void **)(k + 0x20);
        u8 stack_buf[0x40];
        func_800b1b00(tex2, stack_buf, 4);
        while (func_800b1ec4(stack_buf) != 0) {
            u32 count = *(u32 *)(stack_buf + 0x34);
            u16 *p10 = *(u16 **)(stack_buf + 0x38);
            u16 val = *(u16 *)(k + 0xDA);
            for (u32 n = 0; n < count; n++) {
                p10[0] -= val >> 1;
                p10 += 2;
            }
        }
        *(u16 *)(k + 0xDA) = 0;
    }
}
}
