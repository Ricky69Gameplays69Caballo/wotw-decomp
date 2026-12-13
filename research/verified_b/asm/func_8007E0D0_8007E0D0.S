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
.section .text.func_8007E0D0,"ax"
.globl func_8007E0D0
func_8007E0D0:
    mfmsr r5
    ori r5, r5, 0x900
    xori r5, r5, 0x900
    ori r5, r5, 0x2000
    mtmsr r5
    isync 
    lis r5, -0x8000
    lwz r30, 0xd4(r5)
    lwz r3, 0xd8(r5)
    cmpw r3, r30
    beq .L8007E128
    mflr r29
    cmpwi r3, 0
    beq .L8007E10C
    bl func_8007EC8C
.L8007E10C:
    mr r3, r30
    lhz r30, 0x1a2(r3)
    ori r4, r30, 1
    sth r4, 0x1a2(r3)
    bl func_8007EB64
    sth r30, 0x1a2(r3)
    mtlr r29
.L8007E128:
    stfd f0, 0x100(r31)
    stfd f1, 0x108(r31)
    stfd f2, 0x110(r31)
    stfd f3, 0x118(r31)
    stfd f4, 0x120(r31)
    stfd f5, 0x128(r31)
    stfd f6, 0x130(r31)
    stfd f7, 0x138(r31)
    stfd f8, 0x140(r31)
    stfd f9, 0x148(r31)
    stfd f10, 0x150(r31)
    stfd f11, 0x158(r31)
    stfd f12, 0x160(r31)
    stfd f13, 0x168(r31)
    stfd f14, 0x170(r31)
    stfd f15, 0x178(r31)
    stfd f16, 0x180(r31)
    stfd f17, 0x188(r31)
    stfd f18, 0x190(r31)
    stfd f19, 0x198(r31)
    stfd f20, 0x1a0(r31)
    stfd f21, 0x1a8(r31)
    stfd f22, 0x1b0(r31)
    stfd f23, 0x1b8(r31)
    stfd f24, 0x1c0(r31)
    stfd f25, 0x1c8(r31)
    stfd f26, 0x1d0(r31)
    stfd f27, 0x1d8(r31)
    stfd f28, 0x1e0(r31)
    stfd f29, 0x1e8(r31)
    stfd f30, 0x1f0(r31)
    stfd f31, 0x1f8(r31)
    mfspr r5, 0x398
    isync 
    rlwinm. r5, r5, 3, 0x1f, 0x1f
    beq .L8007E284
    mfspr r5, 0x390
    stw r5, 0x208(r31)
    mfspr r5, 0x391
    stw r5, 0x210(r31)
    mfspr r5, 0x392
    stw r5, 0x218(r31)
    mfspr r5, 0x393
    stw r5, 0x220(r31)
    mfspr r5, 0x394
    stw r5, 0x228(r31)
    mfspr r5, 0x395
    stw r5, 0x230(r31)
    mfspr r5, 0x396
    stw r5, 0x238(r31)
    mfspr r5, 0x397
    stw r5, 0x240(r31)
    li r5, 0
    mtspr 0x390, r5
    isync 
    .long 0xf01f0248   /* psq_st f0, 0x248(r31), 0, 0 */
    .long 0xf03f0250   /* psq_st f1, 0x250(r31), 0, 0 */
    .long 0xf05f0258   /* psq_st f2, 0x258(r31), 0, 0 */
    .long 0xf07f0260   /* psq_st f3, 0x260(r31), 0, 0 */
    .long 0xf09f0268   /* psq_st f4, 0x268(r31), 0, 0 */
    .long 0xf0bf0270   /* psq_st f5, 0x270(r31), 0, 0 */
    .long 0xf0df0278   /* psq_st f6, 0x278(r31), 0, 0 */
    .long 0xf0ff0280   /* psq_st f7, 0x280(r31), 0, 0 */
    .long 0xf11f0288   /* psq_st f8, 0x288(r31), 0, 0 */
    .long 0xf13f0290   /* psq_st f9, 0x290(r31), 0, 0 */
    .long 0xf15f0298   /* psq_st f10, 0x298(r31), 0, 0 */
    .long 0xf17f02a0   /* psq_st f11, 0x2a0(r31), 0, 0 */
    .long 0xf19f02a8   /* psq_st f12, 0x2a8(r31), 0, 0 */
    .long 0xf1bf02b0   /* psq_st f13, 0x2b0(r31), 0, 0 */
    .long 0xf1df02b8   /* psq_st f14, 0x2b8(r31), 0, 0 */
    .long 0xf1ff02c0   /* psq_st f15, 0x2c0(r31), 0, 0 */
    .long 0xf21f02c8   /* psq_st f16, 0x2c8(r31), 0, 0 */
    .long 0xf23f02d0   /* psq_st f17, 0x2d0(r31), 0, 0 */
    .long 0xf25f02d8   /* psq_st f18, 0x2d8(r31), 0, 0 */
    .long 0xf27f02e0   /* psq_st f19, 0x2e0(r31), 0, 0 */
    .long 0xf29f02e8   /* psq_st f20, 0x2e8(r31), 0, 0 */
    .long 0xf2bf02f0   /* psq_st f21, 0x2f0(r31), 0, 0 */
    .long 0xf2df02f8   /* psq_st f22, 0x2f8(r31), 0, 0 */
    .long 0xf2ff0300   /* psq_st f23, 0x300(r31), 0, 0 */
    .long 0xf31f0308   /* psq_st f24, 0x308(r31), 0, 0 */
    .long 0xf33f0310   /* psq_st f25, 0x310(r31), 0, 0 */
    .long 0xf35f0318   /* psq_st f26, 0x318(r31), 0, 0 */
    .long 0xf37f0320   /* psq_st f27, 0x320(r31), 0, 0 */
    .long 0xf39f0328   /* psq_st f28, 0x328(r31), 0, 0 */
    .long 0xf3bf0330   /* psq_st f29, 0x330(r31), 0, 0 */
    .long 0xf3df0338   /* psq_st f30, 0x338(r31), 0, 0 */
    .long 0xf3ff0340   /* psq_st f31, 0x340(r31), 0, 0 */
.L8007E284:
    mffs f0
    stfd f0, 0x200(r31)
    blr 
