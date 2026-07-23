from __future__ import annotations

import mmap
from pathlib import Path

_PAGE_MARKER = b"/Type /Page"


def count_approx_pdf_pages(path: Path) -> int:
    size = path.stat().st_size
    if size == 0:
        return 1

    with path.open("rb") as file_obj:
        with mmap.mmap(file_obj.fileno(), 0, access=mmap.ACCESS_READ) as view:
            return max(_count_page_markers(view), 1)


def _count_page_markers(data: mmap.mmap | bytes) -> int:
    count = 0
    start = 0
    marker_len = len(_PAGE_MARKER)

    while True:
        index = data.find(_PAGE_MARKER, start)
        if index == -1:
            break

        after = index + marker_len
        if after < len(data) and data[after : after + 1] == b"s":
            start = after + 1
            continue

        count += 1
        start = after

    return count
