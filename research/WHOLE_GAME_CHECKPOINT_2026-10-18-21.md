# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-0 not-ready branch

## Frontend state-0 paths

Added an end-to-end candidate for the not-ready branch from the state-0 entry through common-tail join `0x8000F0E8`. The path runs controller reset/polling, stores the poll byte, executes the loader callback with the original vtable adjustment, obtains a zero readiness result, transitions the application-state byte to 2, sets frontend stage bytes to 0 and 6, and joins the frame tail. The true readiness/loading continuation remains unclaimed.

`tools/verify_app_process_state0_notready.py` passes eight DOL differential cases across two frame masks and four controller return values. Its dependencies use controlled returns; the callback is recorded. The state-0 readiness-prefix suite passes 24 cases over both readiness outcomes. After this source edit, all other APP_Process path verifiers were rerun and passed as well.

The inventory now records 12 path slices. They remain path-level evidence and add zero whole-function or byte-coverage credit. The original-source build succeeded and reconciliation passed. Aggregate source totals remain 2,375 routines, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific bytes (31.47%), and 673 assembly fallbacks. The original-source object is relocatable, not a matching DOL; whole-game recovery and the matching-build axis remain unfinished.

Evidence hashes:

- State-0 not-ready report: `afd1b2a2daee7c8db3041ef330826e474f8625eaca725b407656dbcff665b57f`
- State-0 readiness report: `828fd540088e185d28bd432e33048a4c87ff0684a0cedd79ba40543f25f15126`
- Not-ready verifier: `a384c32e616838eeb0d4f385dadb1518b99b1ef5b4ad7a0463d1faa3e2a09fce`
- Candidate source: `cd3f969e48401176d81d9cf90deffba60a1d3a80ce979e6e1c62f164192791ec`
- Inventory builder: `8f311db1ae084fb8383af96ae04f63d74cf126a44fc9b8ef315f780007b66ed4`
- Candidate PPC object: `a981569410bffc320310ebc04126e733c65bfbdda27d4fa5761db89b4c5a7c94`
- Original-source aggregate object: `831423b26be389be81b051776dfdce4d7a10a1c8509e0741be2ad315dfc1eabd`
- Full progress JSON: `0df6bbc7374d164f4080ce4e66c594e0fcfa51b35eb8ddea0ed1723e7587b062`
- Full progress Markdown: `ff0ee393e6289a0c40fe4d6eadc3aeb4d232a2a1e5099eb3156ac0086f5e12a5`
- Reconciled progress remains JSON `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`, Markdown `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`.
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Next work

Recover the ready/loading continuation from the state-0 query, then continue through the remaining APP_Process states and uncovered game systems. Keep path and whole-function accounting separate.
