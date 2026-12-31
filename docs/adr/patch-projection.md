# Keep source coordinates independent of screen layout

A replacement can span different numbers of lines on each side. Wrapping a line, resizing the terminal or switching views must leave a note attached to the same source line.

Project each hunk into rows carrying old and new source coordinates. Keep the terminal and editor separate from patch parsing. Editor handoff releases the terminal and restores the review by path and source line. Highlighting consumes sanitized source and has a fixed budget per patch.

Keep the original hunk boundaries when expanding context. Additional rows can receive notes, but they cannot change the hunk a viewed mark refers to. A wrapped fragment still belongs to the same source row. Test both sides of a replacement and lines present on only one side when changing the [renderer](../../src/view.blood).
