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
.section .text.func_800B1568,"ax"
.globl func_800B1568
func_800B1568:
    stwu r1, -0xe8(r1)
    stfd f14, 0x58(r1)
    stfd f15, 0x60(r1)
    stfd f16, 0x68(r1)
    stfd f17, 0x70(r1)
    stfd f18, 0x78(r1)
    stfd f19, 0x80(r1)
    stfd f20, 0x88(r1)
    stfd f21, 0x90(r1)
    stfd f22, 0x98(r1)
    stfd f23, 0xa0(r1)
    stfd f24, 0xa8(r1)
    stfd f25, 0xb0(r1)
    stfd f26, 0xb8(r1)
    stfd f27, 0xc0(r1)
    stfd f28, 0xc8(r1)
    stfd f29, 0xd0(r1)
    stfd f30, 0xd8(r1)
    stfd f31, 0xe0(r1)
    stmw r28, 0x48(r1)
    mr r30, r3
    mr r28, r9
    li r29, 0
    mr r31, r4
    mr r3, r5
    mr r4, r7
    mr r5, r8
    mr r12, r10
    fmr f14, f1
    cmplw r29, r28
    bge .L800B18FC
.L800B15E4:
    .long 0xe103d000   /* psq_l f8, 0(r3), 1, 5 */
    addi r9, r3, 2
    .long 0xe009d000   /* psq_l f0, 0(r9), 1, 5 */
    addi r11, r3, 4
    .long 0xe0ebd000   /* psq_l f7, 0(r11), 1, 5 */
    lbz r8, 0(r4)
    addi r3, r3, 6
    lbz r0, 1(r4)
    lbz r7, 2(r4)
    addi r4, r4, 3
    .long 0xe3a5a000   /* psq_l f29, 0(r5), 1, 2 */
    addi r9, r5, 1
    .long 0xe3e9a000   /* psq_l f31, 0(r9), 1, 2 */
    addi r11, r5, 2
    .long 0xe04ba000   /* psq_l f2, 0(r11), 1, 2 */
    stfs f2, 0x40(r1)
    slwi r0, r0, 6
    add r9, r12, r0
    slwi r8, r8, 6
    lfs f3, 0x10(r9)
    add r11, r12, r8
    slwi r7, r7, 6
    addi r5, r5, 3
    stfs f3, 0x20(r1)
    fmuls f12, f0, f3
    add r10, r12, r7
    lfs f5, 0x14(r9)
    stfs f5, 0x24(r1)
    fmuls f5, f0, f5
    lfs f9, 0x18(r9)
    stfs f9, 0x28(r1)
    fmuls f13, f0, f9
    lfsx f10, r12, r0
    stfs f10, 0x1c(r1)
    fmadds f12, f8, f10, f12
    lfs f11, 0x10(r11)
    stfs f11, 0xc(r1)
    fmuls f3, f0, f11
    lfs f30, 0x14(r11)
    stfs f30, 0x14(r1)
    fmuls f2, f0, f30
    lfsx f9, r12, r8
    lfs f16, 0x18(r11)
    lis r8, -0x7ff1
    lfs f15, 4(r9)
    fmadds f3, f8, f9, f3
    lfs f17, 8(r9)
    addi r8, r8, 0x7a40
    stfs f9, 8(r1)
    fmuls f1, f0, f16
    fmadds f5, f8, f15, f5
    lfs f10, 4(r11)
    fmadds f13, f8, f17, f13
    stfs f10, 0x10(r1)
    fmadds f2, f8, f10, f2
    lfs f11, 8(r11)
    stfs f11, 0x18(r1)
    fmadds f1, f8, f11, f1
    lfs f30, 0x14(r10)
    lfs f21, 0x20(r9)
    lfs f22, 0x24(r9)
    fmuls f28, f0, f30
    lfs f24, 0x28(r9)
    fmadds f12, f7, f21, f12
    lfs f18, 0x10(r10)
    fmadds f5, f7, f22, f5
    stfs f30, 0x30(r1)
    fmadds f13, f7, f24, f13
    fmuls f6, f0, f18
    lfs f9, 0(r8)
    lfs f11, 4(r10)
    lis r8, -0x7ff1
    fmuls f31, f31, f9
    lfs f20, 0x18(r10)
    lfs f9, 0x30(r9)
    addi r8, r8, 0x7a40
    lfs f4, 0x38(r9)
    fmuls f0, f0, f20
    lfsx f19, r12, r7
    fmadds f9, f9, f14, f12
    lfs f25, 0x20(r11)
    fmadds f4, f4, f14, f13
    lfs f26, 0x24(r11)
    fmadds f6, f8, f19, f6
    lfs f27, 0x28(r11)
    fmadds f3, f7, f25, f3
    lfs f10, 0x34(r9)
    fmadds f2, f7, f26, f2
    stfs f11, 0x2c(r1)
    fmadds f1, f7, f27, f1
    lfs f12, 0x30(r11)
    fmadds f10, f10, f14, f5
    lfs f23, 8(r10)
    fmuls f9, f9, f31
    fmadds f12, f12, f14, f3
    lfs f11, 0x38(r11)
    lfs f3, 0x24(r10)
    fmadds f0, f8, f23, f0
    lfs f13, 0x34(r11)
    fmadds f11, f11, f14, f1
    lfs f30, 0x2c(r1)
    fmuls f10, f10, f31
    lfs f5, 0x20(r10)
    fmadds f13, f13, f14, f2
    stfs f3, 0x34(r1)
    fmadds f8, f8, f30, f28
    lfs f3, 0x28(r10)
    fmadds f6, f7, f5, f6
    lfs f30, 0x34(r1)
    fmuls f4, f4, f31
    lfs f2, 0(r8)
    fmadds f0, f7, f3, f0
    lfs f28, 0x38(r10)
    fmadds f7, f7, f30, f8
    lfs f1, 0x34(r10)
    lis r8, -0x7ff1
    fmuls f29, f29, f2
    addi r8, r8, 0x7a40
    fmadds f1, f1, f14, f7
    lfs f2, 0x30(r10)
    fmadds f28, f28, f14, f0
    lfs f7, 0(r8)
    lfs f0, 0x40(r1)
    fmadds f2, f2, f14, f6
    fmadds f12, f12, f29, f9
    fmuls f30, f0, f7
    fmadds f13, f13, f29, f10
    fmadds f11, f11, f29, f4
    fmadds f2, f2, f30, f12
    fmadds f1, f1, f30, f13
    fmadds f28, f28, f30, f11
    .long 0xe186c000   /* psq_l f12, 0(r6), 1, 4 */
    addi r9, r6, 1
    .long 0xe009c000   /* psq_l f0, 0(r9), 1, 4 */
    addi r11, r6, 2
    .long 0xe1abc000   /* psq_l f13, 0(r11), 1, 4 */
    lfs f9, 0x24(r1)
    fmuls f16, f0, f16
    lfs f7, 0x28(r1)
    fmuls f20, f0, f20
    fmuls f10, f0, f9
    lfs f8, 0x20(r1)
    fmuls f9, f0, f7
    lfs f7, 0x1c(r1)
    fmuls f11, f0, f8
    fmadds f17, f12, f17, f9
    fmadds f8, f12, f7, f11
    lfs f9, 0xc(r1)
    lfs f7, 0x14(r1)
    fmadds f15, f12, f15, f10
    fmuls f11, f0, f9
    fmuls f10, f0, f7
    lfs f9, 8(r1)
    lfs f7, 0x10(r1)
    fmadds f21, f13, f21, f8
    fmadds f11, f12, f9, f11
    lfs f8, 0x2c(r1)
    fmadds f10, f12, f7, f10
    lfs f9, 0x18(r1)
    lfs f7, 0x30(r1)
    fmuls f18, f0, f18
    fmadds f16, f12, f9, f16
    fmadds f22, f13, f22, f15
    lfs f9, 0x34(r1)
    fmadds f24, f13, f24, f17
    fmadds f23, f12, f23, f20
    fmadds f19, f12, f19, f18
    fmuls f0, f0, f7
    fmadds f25, f13, f25, f11
    fmadds f26, f13, f26, f10
    fmadds f27, f13, f27, f16
    fmadds f3, f13, f3, f23
    fmadds f5, f13, f5, f19
    fmadds f12, f12, f8, f0
    fmuls f24, f24, f31
    fmuls f21, f21, f31
    fmuls f22, f22, f31
    fmadds f27, f27, f29, f24
    fmadds f13, f13, f9, f12
    fmadds f25, f25, f29, f21
    fmadds f26, f26, f29, f22
    fmadds f13, f13, f30, f26
    fmadds f3, f3, f30, f27
    fmadds f5, f5, f30, f25
    .long 0xf0bfc000   /* psq_st f5, 0(r31), 1, 4 */
    addi r9, r31, 1
    .long 0xf1a9c000   /* psq_st f13, 0(r9), 1, 4 */
    addi r11, r31, 2
    .long 0xf06bc000   /* psq_st f3, 0(r11), 1, 4 */
    stfs f2, 0(r30)
    addi r29, r29, 1
    stfs f1, 4(r30)
    addi r31, r31, 3
    stfs f28, 8(r30)
    addi r6, r6, 3
    addi r30, r30, 0xc
    cmplw r29, r28
    blt .L800B15E4
.L800B18FC:
    lmw r28, 0x48(r1)
    lfd f14, 0x58(r1)
    lfd f15, 0x60(r1)
    lfd f16, 0x68(r1)
    lfd f17, 0x70(r1)
    lfd f18, 0x78(r1)
    lfd f19, 0x80(r1)
    lfd f20, 0x88(r1)
    lfd f21, 0x90(r1)
    lfd f22, 0x98(r1)
    lfd f23, 0xa0(r1)
    lfd f24, 0xa8(r1)
    lfd f25, 0xb0(r1)
    lfd f26, 0xb8(r1)
    lfd f27, 0xc0(r1)
    lfd f28, 0xc8(r1)
    lfd f29, 0xd0(r1)
    lfd f30, 0xd8(r1)
    lfd f31, 0xe0(r1)
    addi r1, r1, 0xe8
    blr 
