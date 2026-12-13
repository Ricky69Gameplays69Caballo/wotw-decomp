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
.section .text.OSExceptionVector,"ax"
.globl OSExceptionVector
OSExceptionVector:
    mtspr 0x110, r4
    lwz r4, 0xc0(0)
    stw r3, 0xc(r4)
    mfspr r3, 0x110
    stw r3, 0x10(r4)
    stw r5, 0x14(r4)
    lhz r3, 0x1a2(r4)
    ori r3, r3, 2
    sth r3, 0x1a2(r4)
    mfcr r3
    stw r3, 0x80(r4)
    mflr r3
    stw r3, 0x84(r4)
    mfctr r3
    stw r3, 0x88(r4)
    mfxer r3
    stw r3, 0x8c(r4)
    mfspr r3, 0x1a
    stw r3, 0x198(r4)
    mfspr r3, 0x1b
    stw r3, 0x19c(r4)
    mr r5, r3
    nop 
    mfmsr r3
    ori r3, r3, 0x30
    mtspr 0x1b, r3
    li r3, 0
    lwz r4, 0xd4(0)
    rlwinm. r5, r5, 0, 0x1e, 0x1e
    bne .L80088EC0
    lis r5, -0x7ff7
    addi r5, r5, -0x712c
    mtspr 0x1a, r5
    rfi 
.L80088EC0:
    rlwinm r5, r3, 2, 0x16, 0x1d
    lwz r5, 0x3000(r5)
    mtspr 0x1a, r5
    rfi 
    nop 
    stw r0, 0(r4)
