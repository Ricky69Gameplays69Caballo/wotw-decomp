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
.section .text.func_800BB9E4,"ax"
.globl func_800BB9E4
func_800BB9E4:
    stwu r1, -0x18(r1)
    stmw r29, 0xc(r1)
    lwz r10, 0x10(r4)
    li r8, 0
    cmpwi r10, 0
    beq .L800BBB0C
    lhz r9, 0xe(r4)
    cmpwi r9, 0
    beq .L800BBB0C
    mulli r9, r9, 0xc
    lha r0, 0x2e(r5)
    addi r11, r5, 0x2e
    mr r29, r11
    cmpwi r0, -1
    addi r9, r9, -0xc
    add r30, r10, r9
    beq .L800BBB0C
    addi r31, r5, 0x44
.L800BBA2C:
    add r0, r8, r8
    lhz r9, 0xe(r4)
    lhax r11, r11, r0
    addi r5, r8, 1
    cmpw r11, r9
    bge .L800BBAF4
    mulli r11, r11, 0xc
    lwz r9, 0x10(r4)
    slwi r0, r8, 2
    lwz r12, 4(r30)
    li r10, 0
    lfsx f8, r31, r0
    lhzx r6, r9, r11
    add r7, r9, r11
    cmplw r10, r6
    bge .L800BBAF4
    cmpwi cr7, r8, 0
    li r8, 0
.L800BBA74:
    lwz r9, 8(r7)
    add r11, r10, r10
    lhzx r0, r11, r9
    mulli r0, r0, 6
    add r11, r3, r0
    bne cr7, .L800BBAA0
    add r9, r12, r0
    .long 0xe129d000   /* psq_l f9, 0(r9), 1, 5 */
    .long 0xe149d002   /* psq_l f10, 2(r9), 1, 5 */
    .long 0xe169d004   /* psq_l f11, 4(r9), 1, 5 */
    b .L800BBAAC
.L800BBAA0:
    .long 0xe12bd000   /* psq_l f9, 0(r11), 1, 5 */
    .long 0xe14bd002   /* psq_l f10, 2(r11), 1, 5 */
    .long 0xe16bd004   /* psq_l f11, 4(r11), 1, 5 */
.L800BBAAC:
    lwz r9, 4(r7)
    add r9, r9, r8
    .long 0xe009d000   /* psq_l f0, 0(r9), 1, 5 */
    .long 0xe1a9d002   /* psq_l f13, 2(r9), 1, 5 */
    .long 0xe189d004   /* psq_l f12, 4(r9), 1, 5 */
    fsubs f0, f0, f9
    fsubs f13, f13, f10
    fsubs f12, f12, f11
    fmadds f13, f13, f8, f10
    fmadds f12, f12, f8, f11
    fmadds f0, f0, f8, f9
    .long 0xf00bd000   /* psq_st f0, 0(r11), 1, 5 */
    .long 0xf1abd002   /* psq_st f13, 2(r11), 1, 5 */
    .long 0xf18bd004   /* psq_st f12, 4(r11), 1, 5 */
    addi r10, r10, 1
    addi r8, r8, 6
    cmplw r10, r6
    blt .L800BBA74
.L800BBAF4:
    mr r8, r5
    mr r11, r29
    add r0, r8, r8
    lhax r9, r11, r0
    cmpwi r9, -1
    bne .L800BBA2C
.L800BBB0C:
    lmw r29, 0xc(r1)
    addi r1, r1, 0x18
    blr 
