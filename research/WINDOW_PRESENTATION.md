# Buffered Windows presentation

The animated preview previously painted its background directly into the visible
window in `WM_PAINT`, then stretched the game image and drew the instruction
footer. Every timer-driven repaint could briefly expose the cleared background,
causing a flash even though the software game frame was already complete.

`port/texture_window.cpp` now keeps a compatible memory DC and bitmap sized to
the client area. The background, letterbox, game image and footer are drawn into
that buffer. One `BitBlt` presents the completed client image. The existing
`WM_ERASEBKGND` suppression remains in place. `WM_PRINTCLIENT` uses the same
composition path for captures. This applies to Quick Game, other menus and the
asset viewer without changing their scene rendering or animation logic.

The bitmap and DC are reused until the client dimensions change. Reallocation
creates the replacement before releasing the previous buffer. The selected
stock bitmap is restored before deletion, and all retained GDI resources are
released at window destruction. Minimized windows skip drawing a zero-size
client area.

Every existing native window-capture test now also performs 24 forced redraws
and resizes, restores the original dimensions, and compares every captured pixel
with the initial client image. It checks that repaint messages were serviced
and the process's GDI-object count stayed within two objects of the baseline,
catching retained bitmaps/DCs across resize operations. Input changes are tested
after this repaint check as before.

`tools/verify_quick_screen.py` requires this repaint check and records
`buffered_repaint_verified` and `resize_redraws` in the presentation report.
The combined status exposes these fields in `native_quick_screen`.

The full regression runner passed on 2026-10-12 with executable SHA-256
`e572f5551b699bd5a4d692f19ff4f047075d07e68c025810d3de25b2029d3e7a`.
The ignored log is `build/research/buffered-presentation-full-run.log`.
