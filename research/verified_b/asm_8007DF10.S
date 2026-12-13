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
.section .text.asm_region_8007DF10,"ax"
.globl asm_region_8007DF10
asm_region_8007DF10:
    mfmsr r5
    ori r5, r5, 0x900
    xori r5, r5, 0x900
    ori r5, r5, 0x2000
    mtmsr r5
    isync 
    lfd f0, 0x200(r31)
    mtfsf 0xff, f0
    mfspr r5, 0x398
    isync 
    rlwinm. r5, r5, 3, 0x1f, 0x1f
    beq .L8007E00C
    li r5, 0
    mtspr 0x390, r5
    isync 
    .long 0xe01f0248   /* psq_l f0, 0x248(r31), 0, 0 */
    .long 0xe03f0250   /* psq_l f1, 0x250(r31), 0, 0 */
    .long 0xe05f0258   /* psq_l f2, 0x258(r31), 0, 0 */
    .long 0xe07f0260   /* psq_l f3, 0x260(r31), 0, 0 */
    .long 0xe09f0268   /* psq_l f4, 0x268(r31), 0, 0 */
    .long 0xe0bf0270   /* psq_l f5, 0x270(r31), 0, 0 */
    .long 0xe0df0278   /* psq_l f6, 0x278(r31), 0, 0 */
    .long 0xe0ff0280   /* psq_l f7, 0x280(r31), 0, 0 */
    .long 0xe11f0288   /* psq_l f8, 0x288(r31), 0, 0 */
    .long 0xe13f0290   /* psq_l f9, 0x290(r31), 0, 0 */
    .long 0xe15f0298   /* psq_l f10, 0x298(r31), 0, 0 */
    .long 0xe17f02a0   /* psq_l f11, 0x2a0(r31), 0, 0 */
    .long 0xe19f02a8   /* psq_l f12, 0x2a8(r31), 0, 0 */
    .long 0xe1bf02b0   /* psq_l f13, 0x2b0(r31), 0, 0 */
    .long 0xe1df02b8   /* psq_l f14, 0x2b8(r31), 0, 0 */
    .long 0xe1ff02c0   /* psq_l f15, 0x2c0(r31), 0, 0 */
    .long 0xe21f02c8   /* psq_l f16, 0x2c8(r31), 0, 0 */
    .long 0xe23f02d0   /* psq_l f17, 0x2d0(r31), 0, 0 */
    .long 0xe25f02d8   /* psq_l f18, 0x2d8(r31), 0, 0 */
    .long 0xe27f02e0   /* psq_l f19, 0x2e0(r31), 0, 0 */
    .long 0xe29f02e8   /* psq_l f20, 0x2e8(r31), 0, 0 */
    .long 0xe2bf02f0   /* psq_l f21, 0x2f0(r31), 0, 0 */
    .long 0xe2df02f8   /* psq_l f22, 0x2f8(r31), 0, 0 */
    .long 0xe2ff0300   /* psq_l f23, 0x300(r31), 0, 0 */
    .long 0xe31f0308   /* psq_l f24, 0x308(r31), 0, 0 */
    .long 0xe33f0310   /* psq_l f25, 0x310(r31), 0, 0 */
    .long 0xe35f0318   /* psq_l f26, 0x318(r31), 0, 0 */
    .long 0xe37f0320   /* psq_l f27, 0x320(r31), 0, 0 */
    .long 0xe39f0328   /* psq_l f28, 0x328(r31), 0, 0 */
    .long 0xe3bf0330   /* psq_l f29, 0x330(r31), 0, 0 */
    .long 0xe3df0338   /* psq_l f30, 0x338(r31), 0, 0 */
    .long 0xe3ff0340   /* psq_l f31, 0x340(r31), 0, 0 */
    lwz r5, 0x208(r31)
    mtspr 0x390, r5
    lwz r5, 0x210(r31)
    mtspr 0x391, r5
    lwz r5, 0x218(r31)
    mtspr 0x392, r5
    lwz r5, 0x220(r31)
    mtspr 0x393, r5
    lwz r5, 0x228(r31)
    mtspr 0x394, r5
    lwz r5, 0x230(r31)
    mtspr 0x395, r5
    lwz r5, 0x238(r31)
    mtspr 0x396, r5
    lwz r5, 0x240(r31)
    mtspr 0x397, r5
.L8007E00C:
    lfd f0, 0x100(r31)
    lfd f1, 0x108(r31)
    lfd f2, 0x110(r31)
    lfd f3, 0x118(r31)
    lfd f4, 0x120(r31)
    lfd f5, 0x128(r31)
    lfd f6, 0x130(r31)
    lfd f7, 0x138(r31)
    lfd f8, 0x140(r31)
    lfd f9, 0x148(r31)
    lfd f10, 0x150(r31)
    lfd f11, 0x158(r31)
    lfd f12, 0x160(r31)
    lfd f13, 0x168(r31)
    lfd f14, 0x170(r31)
    lfd f15, 0x178(r31)
    lfd f16, 0x180(r31)
    lfd f17, 0x188(r31)
    lfd f18, 0x190(r31)
    lfd f19, 0x198(r31)
    lfd f20, 0x1a0(r31)
    lfd f21, 0x1a8(r31)
    lfd f22, 0x1b0(r31)
    lfd f23, 0x1b8(r31)
    lfd f24, 0x1c0(r31)
    lfd f25, 0x1c8(r31)
    lfd f26, 0x1d0(r31)
    lfd f27, 0x1d8(r31)
    lfd f28, 0x1e0(r31)
    lfd f29, 0x1e8(r31)
    lfd f30, 0x1f0(r31)
    lfd f31, 0x1f8(r31)
    lis r5, -0x8000
    lwz r3, 0xd4(r5)
    lwz r30, 0xd8(r5)
    cmpw r3, r30
    beq .L8007E0CC
    mflr r29
    bl func_8007EC8C
    cmpwi r30, 0
    beq .L8007E0C8
    mr r3, r30
    lhz r30, 0x1a2(r3)
    ori r4, r30, 1
    sth r4, 0x1a2(r3)
    bl func_8007EB64
    sth r30, 0x1a2(r3)
.L8007E0C8:
    mtlr r29
.L8007E0CC:
    blr 
