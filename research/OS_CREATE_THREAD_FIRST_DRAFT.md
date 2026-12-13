# `OSCreateThread` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers the main entry body of
`OSCreateThread` at `0x8008D540`, implemented as `OSCreateThread_UnverifiedDraft`,
and its local return trampoline at `0x8008D728`, implemented as
`OSThreadReturn_UnverifiedDraft`, in `research/unverified_candidates.cpp`.

The source maps the priority range check, initial thread-state fields, context
initialization callback, argument/stack metadata and sentinel, optional
exception-save fields, interrupt-protected insertion into the global thread
list, and success result. Inputs follow the register usage: thread, entry,
argument, stack top, stack size, priority, and flags.

The trampoline distinguishes detached-thread unlinking from joinable exit
state, stores the return value, then delegates cleanup, waiter wakeup and
rescheduling through host callbacks. The inventory assigns 716 bytes to the
fallback span; these drafts cover its main entry and local trampoline, while
exception-state fields, `OSInitContext`, `func_8008E980`, and
`OSWakeupThread` remain host abstractions. No compiler, build, test, verifier,
emulator, original-code execution, or inventory regeneration was run. The
saved snapshot still reports **237 assembly fallbacks**; these drafts are not
counted as recovered.
