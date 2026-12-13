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
.section .text.__init_data,"ax"
.globl __init_data
__init_data:
    mfmsr r3
    ori r3, r3, 0x2000
    mtmsr r3
    mfspr r3, 0x398
    rlwinm. r3, r3, 3, 0x1f, 0x1f
    beq .L800033D4
    lis r3, -0x8000
    ori r3, r3, 0x332c
    .long 0xe0030000   /* psq_l f0, 0(r3), 0, 0 */
    .long 0x10200090   /* ps_mr f1, f0 */
    .long 0x10400090   /* ps_mr f2, f0 */
    .long 0x10600090   /* ps_mr f3, f0 */
    .long 0x10800090   /* ps_mr f4, f0 */
    .long 0x10a00090   /* ps_mr f5, f0 */
    .long 0x10c00090   /* ps_mr f6, f0 */
    .long 0x10e00090   /* ps_mr f7, f0 */
    .long 0x11000090   /* ps_mr f8, f0 */
    .long 0x11200090   /* ps_mr f9, f0 */
    .long 0x11400090   /* ps_mr f10, f0 */
    .long 0x11600090   /* ps_mr f11, f0 */
    .long 0x11800090   /* ps_mr f12, f0 */
    .long 0x11a00090   /* ps_mr f13, f0 */
    .long 0x11c00090   /* ps_mr f14, f0 */
    .long 0x11e00090   /* ps_mr f15, f0 */
    .long 0x12000090   /* ps_mr f16, f0 */
    .long 0x12200090   /* ps_mr f17, f0 */
    .long 0x12400090   /* ps_mr f18, f0 */
    .long 0x12600090   /* ps_mr f19, f0 */
    .long 0x12800090   /* ps_mr f20, f0 */
    .long 0x12a00090   /* ps_mr f21, f0 */
    .long 0x12c00090   /* ps_mr f22, f0 */
    .long 0x12e00090   /* ps_mr f23, f0 */
    .long 0x13000090   /* ps_mr f24, f0 */
    .long 0x13200090   /* ps_mr f25, f0 */
    .long 0x13400090   /* ps_mr f26, f0 */
    .long 0x13600090   /* ps_mr f27, f0 */
    .long 0x13800090   /* ps_mr f28, f0 */
    .long 0x13a00090   /* ps_mr f29, f0 */
    .long 0x13c00090   /* ps_mr f30, f0 */
    .long 0x13e00090   /* ps_mr f31, f0 */
.L800033D4:
    lis r3, -0x8000
    ori r3, r3, 0x3328
    lfd f0, 0(r3)
    fmr f1, f0
    fmr f2, f0
    fmr f3, f0
    fmr f4, f0
    fmr f5, f0
    fmr f6, f0
    fmr f7, f0
    fmr f8, f0
    fmr f9, f0
    fmr f10, f0
    fmr f11, f0
    fmr f12, f0
    fmr f13, f0
    fmr f14, f0
    fmr f15, f0
    fmr f16, f0
    fmr f17, f0
    fmr f18, f0
    fmr f19, f0
    fmr f20, f0
    fmr f21, f0
    fmr f22, f0
    fmr f23, f0
    fmr f24, f0
    fmr f25, f0
    fmr f26, f0
    fmr f27, f0
    fmr f28, f0
    fmr f29, f0
    fmr f30, f0
    fmr f31, f0
    mtfsf 0xff, f0
    blr 
