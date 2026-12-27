# SPDX-License-Identifier: GPL-3.0-or-later
"""The displayed author name is "Mr-Aurevo"; the developer id, folders and addresses keep theirs."""
from __future__ import annotations

import re
from pathlib import Path

from ui_kit import chrome_config

ROOT = Path(__file__).resolve().parents[1]
# "Mr-Aurevo-X" as a name, not as part of a path or an address.
OLD_NAME = re.compile(r"(?<![/\w])Mr-Aurevo-X(?![/\w])")


def test_developer_name_in_metainfo() -> None:
    (path,) = (ROOT / "packaging/flatpak").glob("*.metainfo.xml")
    text = path.read_text(encoding="utf-8")
    assert "<developer_name>Mr-Aurevo</developer_name>" in text
    assert not OLD_NAME.search(re.sub(r"<!--.*?-->", "", text, flags=re.S))


def test_support_and_legal_texts() -> None:
    for text in chrome_config.DONATE_MESSAGE.values():
        assert "Mr-Aurevo" in text and not OLD_NAME.search(text)
    for path in (ROOT / "ui_kit/legal").glob("*.md"):
        assert not OLD_NAME.search(path.read_text(encoding="utf-8")), path.name


def test_about_and_legal_page() -> None:
    from core import legal

    assert legal.copyright_line() == "© 2026 Mr-Aurevo"
    for lang in ("fr", "en"):
        text = legal.legal_markdown(lang)
        assert "Copyright © 2026 Mr-Aurevo." in text and not OLD_NAME.search(text)
