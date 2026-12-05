"""مدير حزم Disarray — تثبيت محلي بسيط شبه pip.

التخزين:
  <project>/.disarray/packages/<name>/
    package.json   { name, version, main, description? }
    main.dis       (أو المسار في main)

الأوامر:
  install <path>     ينسخ حزمة من مجلد محلي
  uninstall <name>   يحذف الحزمة
  list               يعرض المثبت
  show <name>        تفاصيل حزمة

الاستيراد:
  import "math"      يحلّ الاسم من .disarray/packages/math
"""

from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from dataclasses import dataclass
from typing import Optional


ROOT_DIR = ".disarray"
PACKAGES_DIR = "packages"
META_NAME = "package.json"
DEFAULT_MAIN = "main.dis"
LOCK_NAME = "lock.json"
PACKAGE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


def _validate_package_name(name: str) -> str:
    if not isinstance(name, str) or not PACKAGE_NAME_RE.fullmatch(name):
        raise ValueError(
            "اسم الحزمة غير صالح؛ استخدم حروفًا إنجليزية وأرقامًا و . _ - فقط"
        )
    if name in {".", ".."}:
        raise ValueError("اسم الحزمة غير صالح")
    return name


def _is_within(root: str, path: str) -> bool:
    root_real = os.path.realpath(root)
    path_real = os.path.realpath(path)
    try:
        return os.path.commonpath([root_real, path_real]) == root_real
    except ValueError:
        return False


def _validate_package_entries(src: str) -> None:
    """يرفض الروابط الرمزية داخل الحزمة، حتى لو أضيفت بعد التثبيت."""
    for current, dirs, files in os.walk(src, followlinks=False):
        for entry in dirs + files:
            candidate = os.path.join(current, entry)
            if os.path.islink(candidate):
                raise ValueError(f"الحزمة تحتوي على رابط رمزي غير مسموح: {entry}")


def _validate_package_main_reference(src: str, main: str, *, require_file: bool) -> str:
    """يتحقق من مرجع main دون السماح بالخروج من مجلد الحزمة أو عبور symlink."""
    if (not isinstance(main, str) or not main or os.path.isabs(main)
            or os.path.splitdrive(main)[0]):
        raise ValueError("مسار ملف الدخول لازم يكون نسبيًا داخل الحزمة")
    normalized = os.path.normpath(main)
    if normalized in (".", "..") or normalized.startswith(".." + os.sep):
        raise ValueError("ملف الدخول خارج مجلد الحزمة")
    source_root = os.path.realpath(src)
    main_path = os.path.join(source_root, normalized)
    if not _is_within(source_root, main_path):
        raise ValueError("ملف الدخول خارج مجلد الحزمة")

    # افحص كل مكوّن موجود؛ realpath وحده لا يمنع symlink يشير لداخل الحزمة.
    current = source_root
    for part in normalized.split(os.sep):
        if part in ("", "."):
            continue
        current = os.path.join(current, part)
        if os.path.islink(current):
            raise ValueError("مسار ملف الدخول يمر عبر رابط رمزي غير مسموح")

    if require_file and not os.path.isfile(main_path):
        raise ValueError(f"ملف الدخول غير صالح أو غير موجود: {main}")
    return normalized


def _validate_package_source(src: str, main: str) -> str:
    source_root = os.path.realpath(src)
    normalized = _validate_package_main_reference(source_root, main, require_file=True)
    # لا نتبع روابط رمزية أثناء التثبيت؛ قد تشير إلى ملفات خارج مصدر الحزمة.
    _validate_package_entries(source_root)
    return normalized


def _safe_existing_package_dir(root: str, name: str) -> Optional[str]:
    """يعيد مجلد حزمة حقيقيًا داخل root ويرفض package-dir symlinks."""
    name = _validate_package_name(name)
    candidate = os.path.join(root, name)
    if os.path.islink(candidate):
        raise ValueError("مجلد الحزمة لا يجوز أن يكون رابطًا رمزيًا")
    if not os.path.isdir(candidate):
        return None
    if not _is_within(root, candidate):
        raise ValueError("مجلد الحزمة خارج جذر الحزم")
    return os.path.realpath(candidate)


def _safe_packages_root(start: Optional[str] = None) -> str:
    project = os.path.abspath(project_root(start))
    metadata = os.path.join(project, ROOT_DIR)
    if os.path.islink(metadata):
        raise ValueError("مجلد .disarray لا يجوز أن يكون رابطًا رمزيًا")
    os.makedirs(metadata, exist_ok=True)
    if not _is_within(project, metadata):
        raise ValueError("مجلد بيانات المشروع خارج جذر المشروع")
    root = os.path.join(metadata, PACKAGES_DIR)
    if os.path.islink(root):
        raise ValueError("مجلد packages لا يجوز أن يكون رابطًا رمزيًا")
    os.makedirs(root, exist_ok=True)
    if not _is_within(metadata, root):
        raise ValueError("مجلد الحزم خارج مجلد بيانات المشروع")
    return os.path.realpath(root)


@dataclass
class PackageMeta:
    name: str
    version: str
    main: str = DEFAULT_MAIN
    description: str = ""
    path: str = ""

    def main_path(self) -> str:
        return os.path.join(self.path, self.main)


def project_root(start: Optional[str] = None) -> str:
    """أقرب مجلد فيه .disarray؛ وإلا يرجع إلى نقطة البداية لا cwd العرضي."""
    origin = os.path.abspath(start or os.getcwd())
    if os.path.isfile(origin):
        origin = os.path.dirname(origin)
    cur = origin
    while True:
        if os.path.isdir(os.path.join(cur, ROOT_DIR)):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return origin
        cur = parent


def packages_root(start: Optional[str] = None) -> str:
    return _safe_packages_root(start)


def ensure_packages_dir(start: Optional[str] = None) -> str:
    return _safe_packages_root(start)


def _read_meta(pkg_dir: str) -> PackageMeta:
    if os.path.islink(pkg_dir) or not os.path.isdir(pkg_dir):
        raise ValueError("مجلد الحزمة ليس مجلدًا آمنًا")
    pkg_dir = os.path.realpath(pkg_dir)
    meta_path = os.path.join(pkg_dir, META_NAME)
    name = os.path.basename(pkg_dir)
    version = "0.0.0"
    main = DEFAULT_MAIN
    description = ""
    if os.path.islink(meta_path):
        raise ValueError("ملف package.json لا يجوز أن يكون رابطًا رمزيًا")
    if os.path.isfile(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("package.json لازم يحتوي على كائن JSON")
        name = data.get("name", name)
        version = str(data.get("version", version))
        main = data.get("main", main)
        description = data.get("description", "")
    name = _validate_package_name(name)
    if name != os.path.basename(pkg_dir):
        raise ValueError("اسم الحزمة في package.json لا يطابق مجلدها")
    main = _validate_package_main_reference(pkg_dir, main, require_file=False)
    _validate_package_entries(pkg_dir)
    if not isinstance(description, str):
        raise ValueError("وصف الحزمة لازم يكون نصًا")
    return PackageMeta(name=name, version=version, main=main,
                       description=description, path=pkg_dir)


def list_installed(start: Optional[str] = None) -> list[PackageMeta]:
    root = packages_root(start)
    if not os.path.isdir(root):
        return []
    out = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if os.path.islink(path):
            raise ValueError(f"مجلد الحزمة {name!r} لا يجوز أن يكون رابطًا رمزيًا")
        if os.path.isdir(path):
            if not PACKAGE_NAME_RE.fullmatch(name):
                raise ValueError(f"اسم مجلد الحزمة غير صالح: {name!r}")
            out.append(_read_meta(path))
    return out


def get_package(name: str, start: Optional[str] = None) -> Optional[PackageMeta]:
    _validate_package_name(name)
    root = packages_root(start)
    path = _safe_existing_package_dir(root, name)
    if path is None:
        return None
    return _read_meta(path)


def resolve_package_main(name: str, start: Optional[str] = None) -> Optional[str]:
    """يرجع المسار المطلق لملف الدخول لو الحزمة موجودة."""
    pkg = get_package(name, start)
    if pkg is None:
        return None
    main = pkg.main_path()
    if os.path.isfile(main):
        return os.path.abspath(main)
    # fallback: أي .dis في الجذر
    for fn in sorted(os.listdir(pkg.path)):
        candidate = os.path.join(pkg.path, fn)
        if fn.endswith(".dis") and not os.path.islink(candidate) and _is_within(pkg.path, candidate) and os.path.isfile(candidate):
            return os.path.abspath(candidate)
    return None


def _existing_project_packages_root(project: str) -> Optional[str]:
    """يرجع جذر الحزم الموجود داخل مشروع، دون إنشاء مجلدات أو اتباع symlinks."""
    project = os.path.realpath(os.path.abspath(project))
    metadata = os.path.join(project, ROOT_DIR)
    if os.path.islink(metadata):
        raise ValueError("مجلد .disarray لا يجوز أن يكون رابطًا رمزيًا")
    if not os.path.isdir(metadata):
        return None
    if not _is_within(project, metadata):
        raise ValueError("مجلد بيانات المشروع خارج جذر المشروع")

    root = os.path.join(metadata, PACKAGES_DIR)
    if os.path.islink(root):
        raise ValueError("مجلد packages لا يجوز أن يكون رابطًا رمزيًا")
    if not os.path.isdir(root):
        return None
    if not _is_within(metadata, root):
        raise ValueError("مجلد الحزم خارج مجلد بيانات المشروع")
    return os.path.realpath(root)


def _find_package_in_root(package_root: str, name: str) -> Optional[str]:
    """يبحث في جذر حزم موثّق، ويراجع بيانات الحزمة قبل إرجاع ملفها."""
    candidate = os.path.join(package_root, name)
    if not os.path.lexists(candidate):
        return None
    safe_candidate = _safe_existing_package_dir(package_root, name)
    if safe_candidate is None:
        return None

    meta = _read_meta(safe_candidate)
    main = meta.main_path()
    if (os.path.isfile(main) and not os.path.islink(main)
            and _is_within(safe_candidate, main)):
        return os.path.abspath(main)

    for fn in sorted(os.listdir(safe_candidate)):
        fallback = os.path.join(safe_candidate, fn)
        if (fn.endswith(".dis") and not os.path.islink(fallback)
                and os.path.isfile(fallback)
                and _is_within(safe_candidate, fallback)):
            return os.path.abspath(fallback)
    return None


def find_package_upwards(name: str, from_file: str) -> Optional[str]:
    """يبحث عن حزمة صعودًا من الملف، دون اتباع روابط جذر الحزم الرمزية."""
    _validate_package_name(name)
    # Canonicalize the starting path so traversal is based on its real project tree.
    cur = os.path.dirname(os.path.realpath(os.path.abspath(from_file)))
    while True:
        package_root = _existing_project_packages_root(cur)
        if package_root is not None:
            found = _find_package_in_root(package_root, name)
            if found is not None:
                return found

        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent

    # DISARRAY_PATH is an explicit list of package roots. The configured root
    # itself must be a real directory, not a symlink to an unreviewed location.
    extra = os.environ.get("DISARRAY_PATH", "")
    for part in extra.split(os.pathsep):
        part = part.strip()
        if not part:
            continue
        package_root = os.path.abspath(os.path.expanduser(part))
        if os.path.islink(package_root):
            raise ValueError("جذر DISARRAY_PATH لا يجوز أن يكون رابطًا رمزيًا")
        if not os.path.isdir(package_root):
            continue
        package_root = os.path.realpath(package_root)
        found = _find_package_in_root(package_root, name)
        if found is not None:
            return found
    return None


def _write_lock(start: Optional[str] = None) -> None:
    project = os.path.abspath(project_root(start))
    metadata = os.path.join(project, ROOT_DIR)
    if os.path.islink(metadata) or not _is_within(project, metadata):
        raise ValueError("مجلد بيانات المشروع غير آمن")
    os.makedirs(metadata, exist_ok=True)
    lock_path = os.path.join(metadata, LOCK_NAME)
    if os.path.islink(lock_path):
        raise ValueError("ملف lock لا يجوز أن يكون رابطًا رمزيًا")
    pkgs = list_installed(start)
    data = {
        "packages": {
            p.name: {"version": p.version, "main": p.main}
            for p in pkgs
        }
    }
    fd, temp_path = tempfile.mkstemp(prefix=".lock-", dir=metadata, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temp_path, lock_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def install_from_path(src: str, start: Optional[str] = None) -> PackageMeta:
    """يثبّت حزمة محلية بعد التحقق من الاسم والمسارات والروابط الرمزية."""
    src = os.path.realpath(os.path.abspath(src))
    if not os.path.isdir(src):
        raise FileNotFoundError(src)

    meta_path = os.path.join(src, META_NAME)
    if os.path.isfile(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            data = json.load(f)
        name = data.get("name") or os.path.basename(src.rstrip(os.sep))
        version = str(data.get("version", "0.0.0"))
        main = data.get("main", DEFAULT_MAIN)
        description = data.get("description", "")
    else:
        name = os.path.basename(src.rstrip(os.sep))
        version = "0.0.0"
        main = DEFAULT_MAIN
        description = ""
        if not os.path.isfile(os.path.join(src, main)):
            dis_files = sorted(f for f in os.listdir(src) if f.endswith(".dis"))
            if not dis_files:
                raise ValueError(f"مفيش ملف .dis في {src}")
            main = dis_files[0]

    name = _validate_package_name(name)
    main = _validate_package_source(src, main)
    if not isinstance(description, str):
        raise ValueError("وصف الحزمة لازم يكون نصًا")

    dest_root = ensure_packages_dir(start)
    dest = os.path.join(dest_root, name)
    if os.path.islink(dest) or not _is_within(dest_root, dest):
        raise ValueError("مسار تثبيت الحزمة غير آمن")

    # Stage beside the destination so os.replace stays on one filesystem.
    stage = tempfile.mkdtemp(prefix=f".{name}.stage-", dir=dest_root)
    backup = None
    try:
        shutil.rmtree(stage)
        shutil.copytree(src, stage, symlinks=True)
        meta = {
            "name": name,
            "version": version,
            "main": main,
            "description": description,
        }
        with open(os.path.join(stage, META_NAME), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
            f.write("\n")

        if os.path.lexists(dest):
            if os.path.islink(dest) or not os.path.isdir(dest):
                raise ValueError("وجهة الحزمة ليست مجلدًا آمنًا")
            backup = tempfile.mkdtemp(prefix=f".{name}.backup-", dir=dest_root)
            os.rmdir(backup)
            os.replace(dest, backup)
        try:
            os.replace(stage, dest)
        except Exception:
            if backup and os.path.exists(backup):
                os.replace(backup, dest)
                backup = None
            raise
        if backup and os.path.exists(backup):
            shutil.rmtree(backup)
        _write_lock(start)
        return PackageMeta(name=name, version=version, main=main,
                           description=description, path=dest)
    finally:
        if os.path.exists(stage):
            shutil.rmtree(stage, ignore_errors=True)
        if backup and os.path.exists(backup):
            shutil.rmtree(backup, ignore_errors=True)


def uninstall(name: str, start: Optional[str] = None) -> bool:
    _validate_package_name(name)
    root = packages_root(start)
    path = os.path.join(root, name)
    if os.path.islink(path) or not _is_within(root, path):
        raise ValueError("مسار الحزمة غير آمن")
    if not os.path.isdir(path):
        return False
    shutil.rmtree(path)
    _write_lock(start)
    return True