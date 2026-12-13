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
.section .text.func_8007E4DC,"ax"
.globl func_8007E4DC
func_8007E4DC:
    mflr r31
    stw r31, 0xde8(0)
    rfi 
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    stw r31, 0xdf8(0)
    mfspr r31, 0x1a
    stw r31, 0xdf4(0)
    mfcr r31
    mtspr 0x110, r31
    mfxer r31
    mtspr 0x111, r31
    mfspr r31, 0x1b
    stw r31, 0xdf0(0)
    rlwinm r31, r31, 0x10, 0x1a, 0x1f
    cmpwi r31, 0x10
    bne .L8007E558
    lis r31, -0x7fe8
    ori r31, r31, 0x3a48
    clrlwi r31, r31, 4
    lwz r31, 0(r31)
    cmpwi r31, 0
    bne .L8007E558
    mfspr r31, 0x110
    mtcrf 0xff, r31
    mfspr r31, 0x111
    mtxer r31
    lwz r31, 0xdf8(0)
    b func_801ED228
.L8007E558:
    mfspr r31, 0x110
    mtcrf 0xff, r31
    mfspr r31, 0x111
    mtxer r31
    mfmsr r31
    ori r31, r31, 0x30
    mtspr 0x1b, r31
    lis r31, -0x7ff9
    ori r31, r31, 0xe5a8
    mtspr 0x1a, r31
    mflr r31
    stw r31, 0xdec(0)
    bl func_8007E58C
