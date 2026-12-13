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
.section .text.__OSLoadFPUContext,"ax"
.globl __OSLoadFPUContext
__OSLoadFPUContext:
    lhz r5, 0x1a2(r4)
    clrlwi. r5, r5, 0x1f
    beq .L8008A264
    lfd f0, 0x190(r4)
    mtfsf 0xff, f0
    mfspr r5, 0x398
    rlwinm. r5, r5, 3, 0x1f, 0x1f
    beq .L8008A1E4
    .long 0xe00401c8   /* psq_l f0, 0x1c8(r4), 0, 0 */
    .long 0xe02401d0   /* psq_l f1, 0x1d0(r4), 0, 0 */
    .long 0xe04401d8   /* psq_l f2, 0x1d8(r4), 0, 0 */
    .long 0xe06401e0   /* psq_l f3, 0x1e0(r4), 0, 0 */
    .long 0xe08401e8   /* psq_l f4, 0x1e8(r4), 0, 0 */
    .long 0xe0a401f0   /* psq_l f5, 0x1f0(r4), 0, 0 */
    .long 0xe0c401f8   /* psq_l f6, 0x1f8(r4), 0, 0 */
    .long 0xe0e40200   /* psq_l f7, 0x200(r4), 0, 0 */
    .long 0xe1040208   /* psq_l f8, 0x208(r4), 0, 0 */
    .long 0xe1240210   /* psq_l f9, 0x210(r4), 0, 0 */
    .long 0xe1440218   /* psq_l f10, 0x218(r4), 0, 0 */
    .long 0xe1640220   /* psq_l f11, 0x220(r4), 0, 0 */
    .long 0xe1840228   /* psq_l f12, 0x228(r4), 0, 0 */
    .long 0xe1a40230   /* psq_l f13, 0x230(r4), 0, 0 */
    .long 0xe1c40238   /* psq_l f14, 0x238(r4), 0, 0 */
    .long 0xe1e40240   /* psq_l f15, 0x240(r4), 0, 0 */
    .long 0xe2040248   /* psq_l f16, 0x248(r4), 0, 0 */
    .long 0xe2240250   /* psq_l f17, 0x250(r4), 0, 0 */
    .long 0xe2440258   /* psq_l f18, 0x258(r4), 0, 0 */
    .long 0xe2640260   /* psq_l f19, 0x260(r4), 0, 0 */
    .long 0xe2840268   /* psq_l f20, 0x268(r4), 0, 0 */
    .long 0xe2a40270   /* psq_l f21, 0x270(r4), 0, 0 */
    .long 0xe2c40278   /* psq_l f22, 0x278(r4), 0, 0 */
    .long 0xe2e40280   /* psq_l f23, 0x280(r4), 0, 0 */
    .long 0xe3040288   /* psq_l f24, 0x288(r4), 0, 0 */
    .long 0xe3240290   /* psq_l f25, 0x290(r4), 0, 0 */
    .long 0xe3440298   /* psq_l f26, 0x298(r4), 0, 0 */
    .long 0xe36402a0   /* psq_l f27, 0x2a0(r4), 0, 0 */
    .long 0xe38402a8   /* psq_l f28, 0x2a8(r4), 0, 0 */
    .long 0xe3a402b0   /* psq_l f29, 0x2b0(r4), 0, 0 */
    .long 0xe3c402b8   /* psq_l f30, 0x2b8(r4), 0, 0 */
    .long 0xe3e402c0   /* psq_l f31, 0x2c0(r4), 0, 0 */
.L8008A1E4:
    lfd f0, 0x90(r4)
    lfd f1, 0x98(r4)
    lfd f2, 0xa0(r4)
    lfd f3, 0xa8(r4)
    lfd f4, 0xb0(r4)
    lfd f5, 0xb8(r4)
    lfd f6, 0xc0(r4)
    lfd f7, 0xc8(r4)
    lfd f8, 0xd0(r4)
    lfd f9, 0xd8(r4)
    lfd f10, 0xe0(r4)
    lfd f11, 0xe8(r4)
    lfd f12, 0xf0(r4)
    lfd f13, 0xf8(r4)
    lfd f14, 0x100(r4)
    lfd f15, 0x108(r4)
    lfd f16, 0x110(r4)
    lfd f17, 0x118(r4)
    lfd f18, 0x120(r4)
    lfd f19, 0x128(r4)
    lfd f20, 0x130(r4)
    lfd f21, 0x138(r4)
    lfd f22, 0x140(r4)
    lfd f23, 0x148(r4)
    lfd f24, 0x150(r4)
    lfd f25, 0x158(r4)
    lfd f26, 0x160(r4)
    lfd f27, 0x168(r4)
    lfd f28, 0x170(r4)
    lfd f29, 0x178(r4)
    lfd f30, 0x180(r4)
    lfd f31, 0x188(r4)
.L8008A264:
    blr 
