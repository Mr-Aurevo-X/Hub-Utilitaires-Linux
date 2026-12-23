# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit tests: password generator, hash, batch file operations, rename safety."""

from __future__ import annotations

import hashlib
import math
import string
import zlib
from pathlib import Path

import pytest

from core import batchutil, generate, hashutil, rename


# --- password generator -------------------------------------------------------


def test_password_uses_secrets_module(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    real_choice = generate.secrets.choice

    def spy(seq):  # type: ignore[no-untyped-def]
        calls.append("x")
        return real_choice(seq)

    monkeypatch.setattr(generate.secrets, "choice", spy)
    pwd, _bits = generate.password(20)
    assert len(pwd) == 20
    assert len(calls) == 20


def test_password_length_is_clamped() -> None:
    assert len(generate.password(1)[0]) == 4
    assert len(generate.password(999)[0]) == 128


def test_password_respects_classes_and_entropy() -> None:
    pwd, bits = generate.password(32, lower=False, upper=False, digits=True, symbols=False)
    assert set(pwd) <= set(string.digits)
    assert bits == pytest.approx(32 * math.log2(10))
    pwd, _ = generate.password(64, lower=True, upper=False, digits=False, symbols=True)
    assert set(pwd) <= set(string.ascii_lowercase) | set(generate._SYMBOLS)


def test_password_without_any_class_is_refused() -> None:
    with pytest.raises(generate.GenerateError):
        generate.password(16, lower=False, upper=False, digits=False, symbols=False)


def test_password_ensure_classes_always_has_each_class() -> None:
    for _ in range(200):
        pwd, _ = generate.password(4, symbols=True, ensure_classes=True)
        assert any(c in string.ascii_lowercase for c in pwd)
        assert any(c in string.ascii_uppercase for c in pwd)
        assert any(c in string.digits for c in pwd)
        assert any(c in generate._SYMBOLS for c in pwd)


def test_password_outputs_are_not_repeated() -> None:
    batch = {generate.password(16)[0] for _ in range(500)}
    assert len(batch) == 500


def test_password_distribution_covers_alphabet() -> None:
    text = "".join(generate.password(128, upper=False, digits=False)[0] for _ in range(40))
    assert set(text) == set(string.ascii_lowercase)


def test_pin_and_passphrase_bounds() -> None:
    assert len(generate.pin(1)) == 4 and generate.pin(1).isdigit()
    assert len(generate.pin(99)) == 12
    words = generate.passphrase(1).split("-")
    assert len(words) == 3
    assert all(w in generate._WORDS for w in words)
    assert len(generate.passphrase(99).split("-")) == 12
    assert generate.passphrase_bits(4) == pytest.approx(4 * math.log2(len(generate._WORDS)))


# --- hash ---------------------------------------------------------------------


@pytest.mark.parametrize("algo", ["sha256", "sha512", "md5", "sha1", "blake2b"])
def test_file_hash_matches_hashlib(tmp_path: Path, algo: str) -> None:
    data = b"abc" * 500_000  # > 1 chunk
    target = tmp_path / "f.bin"
    target.write_bytes(data)
    assert hashutil.file_hash(target, algo) == hashlib.new(algo, data).hexdigest()


def test_file_hash_crc32_and_empty(tmp_path: Path) -> None:
    target = tmp_path / "f"
    target.write_bytes(b"123456789")
    assert hashutil.file_hash(target, "crc32") == f"{zlib.crc32(b'123456789'):08x}" == "cbf43926"
    empty = tmp_path / "e"
    empty.write_bytes(b"")
    assert hashutil.file_hash(empty) == hashlib.sha256(b"").hexdigest()


def test_unknown_algo_rejected(tmp_path: Path) -> None:
    target = tmp_path / "f"
    target.write_bytes(b"x")
    with pytest.raises(ValueError):
        hashutil.file_hash(target, "rot13")


def test_hmac_rfc4231_case2(tmp_path: Path) -> None:
    target = tmp_path / "msg"
    target.write_bytes(b"what do ya want for nothing?")
    assert hashutil.file_hmac(target, "Jefe") == (
        "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"
    )


def test_matches_ignores_case_and_spaces(tmp_path: Path) -> None:
    target = tmp_path / "f"
    target.write_bytes(b"abc")
    digest = hashlib.sha256(b"abc").hexdigest().upper()
    assert hashutil.matches(target, f" {digest[:10]} {digest[10:]} ")
    assert not hashutil.matches(target, "")


def test_manifest_roundtrip_and_tamper(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("a")
    (tmp_path / "sub" / "b file.txt").write_text("b")
    text = hashutil.checksums_manifest(tmp_path)
    assert dict((r, s) for r, s in hashutil.verify_manifest(tmp_path, text)) == {
        "a.txt": "OK",
        "sub/b file.txt": "OK",
    }
    (tmp_path / "a.txt").write_text("changed")
    (tmp_path / "sub" / "b file.txt").unlink()
    rows = dict(hashutil.verify_manifest(tmp_path, text))
    assert rows == {"a.txt": "DIFF", "sub/b file.txt": "MANQUANT"}


def test_manifest_accepts_binary_marker() -> None:
    assert hashutil.parse_manifest_line("ABCDEF *file.bin") == ("abcdef", "file.bin")
    assert hashutil.parse_manifest_line("# comment") is None
    assert hashutil.parse_manifest_line("lonely") is None


# --- batch file operations ----------------------------------------------------


def test_move_copies_never_moves_last_original(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "x").mkdir(parents=True)
    for rel in ("one.txt", "x/one.txt", "two.txt"):
        (src / rel).write_text("same")
    groups = batchutil.sha256_duplicates(src).groups
    assert len(groups) == 1 and len(groups[0]) == 3
    dest = tmp_path / "doublons"
    moved = batchutil.move_copies(groups, dest)
    assert len(moved) == 2
    left = [p for p in src.rglob("*") if p.is_file()]
    assert len(left) == 1
    assert sorted(p.name for p in dest.iterdir()) == sorted(m.name for m in moved)
    assert all(p.read_text() == "same" for p in dest.iterdir())


def test_duplicates_cancel_returns_truncated(tmp_path: Path) -> None:
    import threading

    for i in range(5):
        (tmp_path / f"{i}.txt").write_text("x")
    cancel = threading.Event()
    cancel.set()
    hits = batchutil.sha256_duplicates(tmp_path, cancel=cancel)
    assert hits.truncated
    assert hits.groups == []


def test_batch_skips_hidden_and_does_not_follow_symlinked_dirs(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.txt").write_text("dup")
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt").write_text("dup")
    (root / ".hidden.txt").write_text("dup")
    (root / "link").symlink_to(outside, target_is_directory=True)
    hits = batchutil.sha256_duplicates(root)
    assert hits.groups == []


def test_invalid_root_raises(tmp_path: Path) -> None:
    with pytest.raises(batchutil.BatchError):
        batchutil.empty_files(tmp_path / "missing")


# --- rename safety ------------------------------------------------------------


@pytest.fixture()
def _undo_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))


def test_rename_overwrite_never_merges_two_selected_files(tmp_path: Path, _undo_home: None) -> None:
    work = tmp_path / "w"
    work.mkdir()
    for name in ("a.txt", "b.txt"):
        (work / name).write_text(name)
    rows = rename.preview([work / "a.txt", work / "b.txt"], "", "same.txt", collision="overwrite")
    assert len({new for _src, new in rows}) == 2
    rename.apply(rows, overwrite=True)
    contents = sorted(p.read_text() for p in work.iterdir())
    assert contents == ["a.txt", "b.txt"]


def test_rename_overwrite_still_replaces_unselected_file(tmp_path: Path, _undo_home: None) -> None:
    work = tmp_path / "w"
    work.mkdir()
    (work / "a.txt").write_text("new")
    (work / "old.txt").write_text("old")
    rows = rename.preview([work / "a.txt"], "", "old.txt", collision="overwrite")
    rename.apply(rows, overwrite=True)
    assert [p.name for p in work.iterdir()] == ["old.txt"]
    assert (work / "old.txt").read_text() == "new"


def test_rename_apply_refuses_duplicate_targets(tmp_path: Path, _undo_home: None) -> None:
    work = tmp_path / "w"
    work.mkdir()
    for name in ("a", "b"):
        (work / name).write_text(name)
    with pytest.raises(rename.RenameError):
        rename.apply([(work / "a", "c"), (work / "b", "c")], overwrite=True)
    assert sorted(p.name for p in work.iterdir()) == ["a", "b"]


def test_rename_conflict_after_preview_changes_nothing(tmp_path: Path, _undo_home: None) -> None:
    work = tmp_path / "w"
    work.mkdir()
    for name in ("x.txt", "y.txt"):
        (work / name).write_text(name)
    rows = rename.preview([work / "x.txt", work / "y.txt"], r"^", "new_")
    (work / "new_y.txt").write_text("appeared later")
    with pytest.raises(rename.RenameError):
        rename.apply(rows)
    assert sorted(p.name for p in work.iterdir()) == ["new_y.txt", "x.txt", "y.txt"]


def test_rename_os_error_midway_rolls_back(
    tmp_path: Path, _undo_home: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    work = tmp_path / "w"
    work.mkdir()
    for name in ("1.txt", "2.txt", "3.txt"):
        (work / name).write_text(name)
    rows = rename.preview(sorted(work.iterdir()), r"^", "r_")
    real_rename = Path.rename
    state = {"n": 0}

    def flaky(self: Path, target):  # type: ignore[no-untyped-def]
        if Path(target).name.startswith("r_"):
            state["n"] += 1
            if state["n"] == 2:
                raise OSError("disk full")
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", flaky)
    with pytest.raises(rename.RenameError):
        rename.apply(rows)
    monkeypatch.setattr(Path, "rename", real_rename)
    names = sorted(p.name for p in work.iterdir())
    assert names == ["1.txt", "2.txt", "3.txt"]
    assert all((work / n).read_text() == n for n in names)


def test_rename_swap_names_in_one_batch(tmp_path: Path, _undo_home: None) -> None:
    work = tmp_path / "w"
    work.mkdir()
    (work / "a").write_text("A")
    (work / "b").write_text("B")
    rename.apply([(work / "a", "b"), (work / "b", "a")])
    assert (work / "a").read_text() == "B"
    assert (work / "b").read_text() == "A"
    rename.undo_last()
    assert (work / "a").read_text() == "A"


def test_rename_target_cannot_leave_folder(tmp_path: Path) -> None:
    (tmp_path / "f").write_text("x")
    rows = rename.preview([tmp_path / "f"], "", "../escape")
    assert rows == [(tmp_path / "f", "escape")]
    with pytest.raises(rename.RenameError):
        rename.preview([tmp_path / "f"], "", "..")


# --- UI: every sidebar page must build ---------------------------------------


def test_every_nav_page_builds() -> None:
    gi = pytest.importorskip("gi")

    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from gi.repository import Adw, Gtk

    if not Gtk.init_check():
        pytest.skip("no display")
    from ui.main_window import MainWindow
    from ui.nav import nav_pages

    app = Adw.Application(application_id="org.mraurevox.HubUtilitaires.Test")
    app.register(None)
    win = MainWindow(application=app)
    try:
        for key, _title in nav_pages():
            win._show_page(key)
            assert win._stack.get_visible_child_name() == key
    finally:
        win.destroy()


def test_update_dialog_body_without_html_url() -> None:
    from core.update_fetch import format_update_dialog_body
    from core.update_url import FLATPAK_PUBLIC_RELEASES

    body = format_update_dialog_body({"version": "9.9.9", "current": "1.1.6"})
    assert FLATPAK_PUBLIC_RELEASES in body


def test_broken_symlinks_reports_loops(tmp_path: Path) -> None:
    (tmp_path / "a").symlink_to(tmp_path / "b")
    (tmp_path / "b").symlink_to(tmp_path / "a")
    (tmp_path / "ok").write_text("x")
    (tmp_path / "good").symlink_to(tmp_path / "ok")
    hits = batchutil.broken_symlinks(tmp_path)
    assert sorted(p.name for p in hits.paths) == ["a", "b"]


# --- update check is opt-in ---------------------------------------------------


def test_update_check_is_off_by_default() -> None:
    from core import settings

    assert settings.DEFAULTS["auto_update_on_startup"] is False
    assert settings.load_settings()["auto_update_on_startup"] is False


def test_update_check_off_for_existing_prefs_without_key() -> None:
    import json

    from core import settings

    settings.settings_path().write_text(json.dumps({"language": "en", "language_chosen": True}))
    assert settings.load_settings()["auto_update_on_startup"] is False


def test_update_check_opt_in_is_kept() -> None:
    pytest.importorskip("gi")
    from core import settings

    data = settings.load_settings()
    data["auto_update_on_startup"] = True
    settings.save_settings(data)
    assert settings.load_settings()["auto_update_on_startup"] is True


def test_startup_does_not_check_updates_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    gi = pytest.importorskip("gi")

    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from gi.repository import Adw, Gtk

    if not Gtk.init_check():
        pytest.skip("no display")
    from core import updater
    from ui.main_window import MainWindow

    def boom(*_a: object, **_k: object) -> None:
        raise AssertionError("network update check at startup")

    monkeypatch.setattr(updater, "check_for_update", boom)
    app = Adw.Application(application_id="org.mraurevox.HubUtilitaires.Test2")
    app.register(None)
    win = MainWindow(application=app)
    try:
        assert win._maybe_check_updates() is False
    finally:
        win.destroy()


# --- Sidebar redraw workaround (GTK 4.24 GPU renderers) ---------------------


def test_sidebar_css_forces_repaint_of_folded_groups() -> None:
    """Transparent sidebar rows leave dotted trails after a fold/unfold on GTK 4.24.

    The theme must give idle headers/rows a near-invisible background, and GTK
    must parse the whole stylesheet without errors.
    """
    from ui_kit import theme

    css = theme.build_css(theme.merge_colors(theme.load_preset(theme.default_preset_id()), {}))
    assert ".nav-sidebar-root .nav-group-header:not(:hover):not(:active)" in css
    assert ".nav-sidebar-root .nav-subitem row:not(:hover)" in css
    assert "rgba(0, 0, 0, 0.01)" in css

    gi = pytest.importorskip("gi")
    gi.require_version("Gtk", "4.0")
    from gi.repository import Gtk

    errors: list[str] = []
    provider = Gtk.CssProvider()
    provider.connect("parsing-error", lambda _p, _s, err: errors.append(err.message))
    provider.load_from_string(css)
    assert errors == []
