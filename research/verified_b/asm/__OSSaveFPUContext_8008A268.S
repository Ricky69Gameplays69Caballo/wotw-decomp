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
.section .text.__OSSaveFPUContext,"ax"
.globl __OSSaveFPUContext
__OSSaveFPUContext:
    lhz r3, 0x1a2(r5)
    ori r3, r3, 1
    sth r3, 0x1a2(r5)
    stfd f0, 0x90(r5)
    stfd f1, 0x98(r5)
    stfd f2, 0xa0(r5)
    stfd f3, 0xa8(r5)
    stfd f4, 0xb0(r5)
    stfd f5, 0xb8(r5)
    stfd f6, 0xc0(r5)
    stfd f7, 0xc8(r5)
    stfd f8, 0xd0(r5)
    stfd f9, 0xd8(r5)
    stfd f10, 0xe0(r5)
    stfd f11, 0xe8(r5)
    stfd f12, 0xf0(r5)
    stfd f13, 0xf8(r5)
    stfd f14, 0x100(r5)
    stfd f15, 0x108(r5)
    stfd f16, 0x110(r5)
    stfd f17, 0x118(r5)
    stfd f18, 0x120(r5)
    stfd f19, 0x128(r5)
    stfd f20, 0x130(r5)
    stfd f21, 0x138(r5)
    stfd f22, 0x140(r5)
    stfd f23, 0x148(r5)
    stfd f24, 0x150(r5)
    stfd f25, 0x158(r5)
    stfd f26, 0x160(r5)
    stfd f27, 0x168(r5)
    stfd f28, 0x170(r5)
    stfd f29, 0x178(r5)
    stfd f30, 0x180(r5)
    stfd f31, 0x188(r5)
    mffs f0
    stfd f0, 0x190(r5)
    lfd f0, 0x90(r5)
    mfspr r3, 0x398
    rlwinm. r3, r3, 3, 0x1f, 0x1f
    beq .L8008A38C
    .long 0xf00501c8   /* psq_st f0, 0x1c8(r5), 0, 0 */
    .long 0xf02501d0   /* psq_st f1, 0x1d0(r5), 0, 0 */
    .long 0xf04501d8   /* psq_st f2, 0x1d8(r5), 0, 0 */
    .long 0xf06501e0   /* psq_st f3, 0x1e0(r5), 0, 0 */
    .long 0xf08501e8   /* psq_st f4, 0x1e8(r5), 0, 0 */
    .long 0xf0a501f0   /* psq_st f5, 0x1f0(r5), 0, 0 */
    .long 0xf0c501f8   /* psq_st f6, 0x1f8(r5), 0, 0 */
    .long 0xf0e50200   /* psq_st f7, 0x200(r5), 0, 0 */
    .long 0xf1050208   /* psq_st f8, 0x208(r5), 0, 0 */
    .long 0xf1250210   /* psq_st f9, 0x210(r5), 0, 0 */
    .long 0xf1450218   /* psq_st f10, 0x218(r5), 0, 0 */
    .long 0xf1650220   /* psq_st f11, 0x220(r5), 0, 0 */
    .long 0xf1850228   /* psq_st f12, 0x228(r5), 0, 0 */
    .long 0xf1a50230   /* psq_st f13, 0x230(r5), 0, 0 */
    .long 0xf1c50238   /* psq_st f14, 0x238(r5), 0, 0 */
    .long 0xf1e50240   /* psq_st f15, 0x240(r5), 0, 0 */
    .long 0xf2050248   /* psq_st f16, 0x248(r5), 0, 0 */
    .long 0xf2250250   /* psq_st f17, 0x250(r5), 0, 0 */
    .long 0xf2450258   /* psq_st f18, 0x258(r5), 0, 0 */
    .long 0xf2650260   /* psq_st f19, 0x260(r5), 0, 0 */
    .long 0xf2850268   /* psq_st f20, 0x268(r5), 0, 0 */
    .long 0xf2a50270   /* psq_st f21, 0x270(r5), 0, 0 */
    .long 0xf2c50278   /* psq_st f22, 0x278(r5), 0, 0 */
    .long 0xf2e50280   /* psq_st f23, 0x280(r5), 0, 0 */
    .long 0xf3050288   /* psq_st f24, 0x288(r5), 0, 0 */
    .long 0xf3250290   /* psq_st f25, 0x290(r5), 0, 0 */
    .long 0xf3450298   /* psq_st f26, 0x298(r5), 0, 0 */
    .long 0xf36502a0   /* psq_st f27, 0x2a0(r5), 0, 0 */
    .long 0xf38502a8   /* psq_st f28, 0x2a8(r5), 0, 0 */
    .long 0xf3a502b0   /* psq_st f29, 0x2b0(r5), 0, 0 */
    .long 0xf3c502b8   /* psq_st f30, 0x2b8(r5), 0, 0 */
    .long 0xf3e502c0   /* psq_st f31, 0x2c0(r5), 0, 0 */
.L8008A38C:
    blr 
