# `__OSGetEffectivePriority` — UNVERIFIED partial draft

This explicitly **UNVERIFIED** draft transcribes the entry routine beginning
at `0x8008D0EC` into `OSGetEffectivePriority_UnverifiedDraft`, and the local
`UnsetRun` helper at `0x8008D084` into `UnsetRun_UnverifiedDraft`, both in
`research/unverified_candidates.cpp`.

It also includes a draft for the local `SetEffectivePriority` routine at
`0x8008D128`, which moves ready threads between priority queues and reorders
blocked/waiting threads in their wait queue. All thread memory and scheduler
globals are passed through host callbacks and explicit fields.

The `SelectThread` routine at `0x8008D2E8` is now drafted as
`SelectThread_UnverifiedDraft`. It models scheduler-disable gating, current
context checks, requeueing a blocked current thread, save/idle context flow,
priority-bitmap selection, ready-queue removal, and the thread/context switch.
Its wait callback may return early when the native host has no interrupt to
wait for; the original routine spins until ready work appears.

It reads the thread's base priority at `+0x2D4`, walks the queue node at
`+0x2F4` through each node's `+0x10` link, reads each waiting thread's
effective priority at `+0x2D0`, and returns the lowest signed priority found.
Memory access is delegated to a host `read_u32` callback.

`UnsetRun` removes a thread from its ready queue, updates neighboring links and
the head/tail, clears the priority bitmap bit when the queue becomes empty, and
clears the thread's queue pointer. It uses host memory read/write callbacks.

Important scope limit: the saved inventory groups a 1,060-byte assembly
fallback from `0x8008D0EC` through `0x8008D510`. This draft covers only the
36-byte `__OSGetEffectivePriority` entry and the 100-byte `UnsetRun` helper.
Other local routine labels in the same span remain untranslated; the fallback
count is unchanged.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved snapshot still reports **237
assembly fallbacks**; this partial draft is not counted as recovered.
