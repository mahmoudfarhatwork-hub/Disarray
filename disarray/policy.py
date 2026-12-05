"""سياسات العزل والصلاحيات لـ Disarray.

المستويات:
  full      — كل شيء متاح (الافتراضي)
  safe      — يقفل shell / exec / HTTP / الكتابة (السلوك القديم لـ --safe)
  readonly  — زي safe + قراءة ملفات فقط (مفيش كتابة أصلًا)
  strict    — حساب ونصوص بس: مفيش ملفات ولا شبكة ولا تنفيذ
  network   — HTTP مسموح على allowlist فقط، من غير shell/exec، كتابة اختيارية بمسارات

أمثلة CLI:
  disarray run --safe prog.dis
  disarray run --policy strict prog.dis
  disarray run --policy network --allow-host api.example.com prog.dis
  disarray run --policy safe --allow-write ./out prog.dis
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Iterable, Optional
from urllib.parse import urlparse

from .errors import IOErr, RuntimeErr


LEVELS = ("full", "safe", "readonly", "strict", "network")


@dataclass
class SecurityPolicy:
    level: str = "full"
    allow_hosts: list[str] = field(default_factory=list)
    allow_write_roots: list[str] = field(default_factory=list)
    audit: list[str] = field(default_factory=list)
    audit_enabled: bool = False

    def __post_init__(self):
        if self.level not in LEVELS:
            raise ValueError(f"مستوى صلاحيات مجهول: {self.level}")
        self.allow_hosts = [h.lower().rstrip(".") for h in self.allow_hosts]
        self.allow_write_roots = [
            os.path.realpath(os.path.abspath(p)) for p in self.allow_write_roots
        ]

    # ---- قدرات ----

    def allows_shell(self) -> bool:
        return self.level == "full"

    def allows_exec_py(self) -> bool:
        return self.level == "full"

    def allows_http(self) -> bool:
        return self.level in ("full", "network")

    def allows_file_write(self) -> bool:
        if self.level == "full":
            return True
        if self.level in ("safe", "readonly", "strict"):
            return False
        # network: فقط لو فيه جذور كتابة
        return bool(self.allow_write_roots)

    def allows_file_read(self) -> bool:
        return self.level != "strict"

    def allows_file_list(self) -> bool:
        return self.level != "strict"

    def register_builtin(self, name: str, unsafe: bool) -> bool:
        """هل نسجّل الدالة في بيئة الآلة؟"""
        if self.level == "full":
            return True
        if self.level == "strict":
            return name not in {
                "shell", "exec_py", "http_get", "http_post",
                "file_write", "file_append", "file_read",
                "file_list", "file_exists", "file_remove", "file_copy",
                "mkdir", "getenv", "path_exists", "path_is_file",
                "path_is_dir", "path_abs",
            }
        if self.level in ("safe", "readonly"):
            return not unsafe
        if self.level == "network":
            if name in ("shell", "exec_py"):
                return False
            if name in ("file_write", "file_append", "mkdir", "file_remove", "file_copy") and not self.allow_write_roots:
                return False
            return True
        return not unsafe

    def check_http(self, url: str) -> None:
        if not self.allows_http():
            raise RuntimeErr("السياسة تمنع HTTP في هذا المستوى")
        if self.level == "full" and not self.allow_hosts:
            return
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme not in ("http", "https") or not host:
            raise IOErr(f"عنوان HTTP غير صالح: {url!r}")
        if self.level == "network" or self.allow_hosts:
            if not self.allow_hosts:
                raise RuntimeErr(
                    "مستوى network يتطلب --allow-host واحد على الأقل"
                )
            ok = any(
                host == h or host.endswith("." + h)
                for h in self.allow_hosts
            )
            if not ok:
                raise RuntimeErr(
                    f"الدومين {host!r} مش في قائمة السماح"
                )
        self._log(f"http {url}")

    def check_write_path(self, path: str) -> None:
        if not self.allows_file_write():
            raise RuntimeErr("السياسة تمنع كتابة الملفات")
        if self.level == "full" and not self.allow_write_roots:
            self._log(f"write {path}")
            return
        # realpath resolves existing symlink components before authorization.
        # This blocks the common symlink-escape case; it is not a replacement
        # for OS-level sandboxing against concurrent path-swap races.
        abspath = os.path.realpath(os.path.abspath(path))
        for root in self.allow_write_roots:
            try:
                if os.path.commonpath([abspath, root]) == root:
                    self._log(f"write {abspath}")
                    return
            except ValueError:
                continue
        raise RuntimeErr(
            f"مسار الكتابة خارج الجذور المسموحة: {path!r}"
        )

    def check_read_path(self, path: str) -> None:
        if not self.allows_file_read():
            raise RuntimeErr("السياسة تمنع قراءة الملفات")
        self._log(f"read {os.path.realpath(os.path.abspath(path))}")

    def check_shell(self) -> None:
        if not self.allows_shell():
            raise RuntimeErr("السياسة تمنع shell()")
        self._log("shell")

    def check_exec_py(self) -> None:
        if not self.allows_exec_py():
            raise RuntimeErr("السياسة تمنع exec_py()")
        self._log("exec_py")

    def _log(self, msg: str) -> None:
        if self.audit_enabled:
            self.audit.append(msg)

    @classmethod
    def from_args(
        cls,
        safe: bool = False,
        policy: Optional[str] = None,
        allow_hosts: Optional[Iterable[str]] = None,
        allow_write: Optional[Iterable[str]] = None,
        audit: bool = False,
    ) -> "SecurityPolicy":
        level = policy or ("safe" if safe else "full")
        return cls(
            level=level,
            allow_hosts=list(allow_hosts or []),
            allow_write_roots=list(allow_write or []),
            audit_enabled=audit,
        )