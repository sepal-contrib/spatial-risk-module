"""Regression: the Run-processing button must not be re-entrant.

``processing`` is only set INSIDE process_task's coroutine, and ``disabled=`` is
a render-time prop that reaches the browser a round-trip after the task is
invoked — so neither actually stops a fast double-click. A second click
re-invokes process_task, and ``TaskAsyncio.__call__`` cancels the in-flight run:
cancellation unwinds the ``with writing(...)`` block (dropping the writer mark)
while the orphaned ``asyncio.to_thread`` executor thread keeps writing rasters
and calling ``project.save()`` — uncancellable. The button must therefore go
through the same synchronous, handler-side ``pending`` guard
``ProjectPanel.confirm_delete`` uses, not straight to the task.
"""

import inspect

from gui.tile.process_tile import ProcessTile


def test_run_processing_button_is_not_re_entrant():
    """Run goes through the synchronous pending guard, never straight to the task."""
    src = inspect.getsource(ProcessTile)
    lines = src.splitlines()

    def guard_follows(signature: str, within: int = 16) -> bool:
        """Whether the synchronous pending guard follows `signature`'s def line.

        Within a few lines, to allow for a leading docstring.
        """
        for i, line in enumerate(lines):
            if signature in line:
                window = "\n".join(lines[i + 1 : i + 1 + within])
                return "if process_task.pending" in window
        return False

    assert guard_follows(
        "def run_processing():"
    ), "run_processing must bail out on process_task.pending before re-invoking it"
    assert "on_click=run_processing" in src  # not on_click=lambda: process_task()
    assert "on_click=lambda: process_task()" not in src


def test_run_handlers_also_refuse_while_processing():
    """A run started before the tile remounted still blocks Run and Harmonize.

    Only the active step's tile is mounted, so leaving Process mid-run and
    coming back gives a fresh ``process_task`` whose ``.pending`` is False
    while the old run is still warping; the app-level ``processing`` flag is
    what still knows.
    """
    lines = inspect.getsource(ProcessTile).splitlines()
    guard = "if process_task.pending or processing.value:"
    for signature in ("def run_processing():", "def harmonize_one("):
        i = next(n for n, line in enumerate(lines) if signature in line)
        window = "\n".join(lines[i + 1 : i + 20])
        call = window.index("process_task()")
        assert guard in window[:call], f"{signature} must check {guard!r} first"
