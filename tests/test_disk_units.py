# SPDX-License-Identifier: GPL-3.0-or-later
"""Sizes of the disk map follow the interface language."""

from __future__ import annotations

import pytest

from core import diskmap, i18n


@pytest.fixture(autouse=True)
def _restore_language():
    before = i18n.language()
    yield
    i18n.set_language(before)


@pytest.mark.parametrize(
    ("lang", "expected"),
    [("fr", ["12 o", "2.0 Kio", "3.0 Mio", "4.0 Gio"]), ("en", ["12 B", "2.0 KiB", "3.0 MiB", "4.0 GiB"])],
)
def test_units(lang: str, expected: list[str]) -> None:
    i18n.set_language(lang)
    assert [diskmap.human_size(n) for n in (12, 2 << 10, 3 << 20, 4 << 30)] == expected
