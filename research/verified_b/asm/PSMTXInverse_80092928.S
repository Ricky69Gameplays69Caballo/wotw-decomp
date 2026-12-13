#define r0 0
#define r1 1
#define r2 2
#define r3 3
#define r4 4
#define r5 5
#define r6 6
#define r7 7
#define r8 8
#define r9 9
#define r10 10
#define r11 11
#define r12 12
#define r13 13
#define r14 14
#define r15 15
#define r16 16
#define r17 17
#define r18 18
#define r19 19
#define r20 20
#define r21 21
#define r22 22
#define r23 23
#define r24 24
#define r25 25
#define r26 26
#define r27 27
#define r28 28
#define r29 29
#define r30 30
#define r31 31
#define f0 0
#define f1 1
#define f2 2
#define f3 3
#define f4 4
#define f5 5
#define f6 6
#define f7 7
#define f8 8
#define f9 9
#define f10 10
#define f11 11
#define f12 12
#define f13 13
#define f14 14
#define f15 15
#define f16 16
#define f17 17
#define f18 18
#define f19 19
#define f20 20
#define f21 21
#define f22 22
#define f23 23
#define f24 24
#define f25 25
#define f26 26
#define f27 27
#define f28 28
#define f29 29
#define f30 30
#define f31 31
#define cr0 0
#define cr1 1
#define cr2 2
#define cr3 3
#define cr4 4
#define cr5 5
#define cr6 6
#define cr7 7
.section .text.PSMTXInverse,"ax"
.globl PSMTXInverse
PSMTXInverse:
    .long 0xe0038000   /* psq_l f0, 0(r3), 1, 0 */
    .long 0xe0230004   /* psq_l f1, 4(r3), 0, 0 */
    .long 0xe0438010   /* psq_l f2, 0x10(r3), 1, 0 */
    .long 0x10c104a0   /* ps_merge10 f6, f1, f0 */
    .long 0xe0630014   /* psq_l f3, 0x14(r3), 0, 0 */
    .long 0xe0838020   /* psq_l f4, 0x20(r3), 1, 0 */
    .long 0x10e314a0   /* ps_merge10 f7, f3, f2 */
    .long 0xe0a30024   /* psq_l f5, 0x24(r3), 0, 0 */
    .long 0x116301b2   /* ps_mul f11, f3, f6 */
    .long 0x110524a0   /* ps_merge10 f8, f5, f4 */
    .long 0x11a501f2   /* ps_mul f13, f5, f7 */
    .long 0x116159f8   /* ps_msub f11, f1, f7, f11 */
    .long 0x11810232   /* ps_mul f12, f1, f8 */
    .long 0x11a36a38   /* ps_msub f13, f3, f8, f13 */
    .long 0x118561b8   /* ps_msub f12, f5, f6, f12 */
    .long 0x11430132   /* ps_mul f10, f3, f4 */
    .long 0x11200172   /* ps_mul f9, f0, f5 */
    .long 0x110100b2   /* ps_mul f8, f1, f2 */
    .long 0x11425178   /* ps_msub f10, f2, f5, f10 */
    .long 0x11214938   /* ps_msub f9, f1, f4, f9 */
    .long 0x110040f8   /* ps_msub f8, f0, f3, f8 */
    .long 0x10e00372   /* ps_mul f7, f0, f13 */
    .long 0x10210828   /* ps_sub f1, f1, f1 */
    .long 0x10e23b3a   /* ps_madd f7, f2, f12, f7 */
    .long 0x10e43afa   /* ps_madd f7, f4, f11, f7 */
    .long 0x10070840   /* ps_cmpo0 cr0, f7, f1 */
    bne .L8009299C
    li r3, 0
    blr 
.L8009299C:
    fres f0, f7
    .long 0xf024800c   /* psq_st f1, 0xc(r4), 1, 0 */
    .long 0x10c0002a   /* ps_add f6, f0, f0 */
    .long 0x10a00032   /* ps_mul f5, f0, f0 */
    .long 0xf024801c   /* psq_st f1, 0x1c(r4), 1, 0 */
    .long 0x1007317c   /* ps_nmsub f0, f7, f5, f6 */
    .long 0xf024802c   /* psq_st f1, 0x2c(r4), 1, 0 */
    .long 0x11ad0018   /* ps_muls0 f13, f13, f0 */
    .long 0x118c0018   /* ps_muls0 f12, f12, f0 */
    .long 0x116b0018   /* ps_muls0 f11, f11, f0 */
    .long 0xf1a40000   /* psq_st f13, 0(r4), 0, 0 */
    .long 0xf1840010   /* psq_st f12, 0x10(r4), 0, 0 */
    .long 0x114a0018   /* ps_muls0 f10, f10, f0 */
    .long 0x11290018   /* ps_muls0 f9, f9, f0 */
    .long 0xf1640020   /* psq_st f11, 0x20(r4), 0, 0 */
    .long 0xf1448008   /* psq_st f10, 8(r4), 1, 0 */
    .long 0x11080018   /* ps_muls0 f8, f8, f0 */
    li r3, 1
    .long 0xf1248018   /* psq_st f9, 0x18(r4), 1, 0 */
    .long 0xf1048028   /* psq_st f8, 0x28(r4), 1, 0 */
    blr 
