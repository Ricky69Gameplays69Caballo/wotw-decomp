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
.section .text.func_8008BC40,"ax"
.globl func_8008BC40
func_8008BC40:
    b .L8008BC60
.L8008BC44:
    mfspr r8, 0x3f0
    ori r8, r8, 8
    mtspr 0x3f0, r8
    isync 
    sync 
    nop 
    b .L8008BC64
.L8008BC60:
    b .L8008BC80
.L8008BC64:
    .long 0x7cac42e6          /* mftb r5 */
.L8008BC68:
    .long 0x7ccc42e6          /* mftb r6 */
    subf r7, r5, r6
    cmplwi r7, 0x1124
    blt .L8008BC68
    nop 
    b .L8008BC84
.L8008BC80:
    b .L8008BCA0
.L8008BC84:
    lis r8, -0x3400
    ori r8, r8, 0x3000
    li r4, 3
    stw r4, 0x24(r8)
    stw r3, 0x24(r8)
    nop 
    b .L8008BCA4
.L8008BCA0:
    b .L8008BCAC
.L8008BCA4:
    nop 
    b .L8008BCA4
.L8008BCAC:
    b .L8008BC44
