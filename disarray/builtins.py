"""المكتبة القياسية لـ Disarray.

كل الدوال الأصلية (builtins) لها نفس الشكل: ``fn(vm, args) -> value``
وتقدر ترمي أخطاء اللغة (TypeErr / ValueErr / ...).
"""

import json as _json
import math as _math
import os as _os
import subprocess as _subprocess
import time as _time
import urllib.request as _urlreq

from .errors import IOErr, RuntimeErr, TypeErr, ValueErr
from .values import Builtin, Closure, is_number, show, type_name

REGISTRY = {}


def builtin(name, min_args=0, max_args=None, unsafe=False):
    """مُزخرِف لتسجيل دالة أصلية."""

    def deco(fn):
        REGISTRY[name] = Builtin(name, fn, min_args, max_args)
        REGISTRY[name].unsafe = unsafe  # type: ignore[attr-defined]
        return fn

    return deco


# ---------- أدوات فحص الوسائط ----------

def _need(vm, args, i, typ, what):
    if len(args) <= i:
        raise TypeErr(f"ناقص وسائط: {what}")
    v = args[i]
    if typ == "num":
        if not is_number(v):
            raise TypeErr(f"{what} لازم يكون رقم، لكن لقينا {type_name(v)}")
    elif typ == "str":
        if not isinstance(v, str):
            raise TypeErr(f"{what} لازم يكون نص، لكن لقينا {type_name(v)}")
    elif typ == "list":
        if not isinstance(v, list):
            raise TypeErr(f"{what} لازم يكون قائمة، لكن لقينا {type_name(v)}")
    elif typ == "map":
        if not isinstance(v, dict):
            raise TypeErr(f"{what} لازم يكون خريطة، لكن لقينا {type_name(v)}")
    elif typ == "fn":
        # MIR closures implement the same callable contract as legacy closures.
        if not isinstance(v, Closure) and not getattr(v, "__disarray_closure__", False):
            raise TypeErr(f"{what} لازم يكون دالة، لكن لقينا {type_name(v)}")
    return v


def _num(vm, args, i=0, what="الوسائط"):
    return _need(vm, args, i, "num", what)


def _str(vm, args, i=0, what="الوسائط"):
    return _need(vm, args, i, "str", what)


def _list(vm, args, i=0, what="الوسائط"):
    return _need(vm, args, i, "list", what)


def _map(vm, args, i=0, what="الوسائط"):
    return _need(vm, args, i, "map", what)


# ---------- إخراج وإدخال ----------

@builtin("print", 0, None)
def b_print(vm, args):
    vm.out.write(" ".join(show(a) for a in args) + "\n")
    return None


@builtin("input", 0, 1)
def b_input(vm, args):
    if args:
        vm.out.write(show(args[0]))
        vm.out.flush()
    line = vm.inp.readline()
    if line == "":
        return ""
    return line.rstrip("\n")


@builtin("type", 1, 1)
def b_type(vm, args):
    return type_name(args[0])


@builtin("str", 1, 1)
def b_str(vm, args):
    return show(args[0])


@builtin("repr", 1, 1)
def b_repr(vm, args):
    from .values import repr_value
    return repr_value(args[0])


@builtin("int", 1, 1)
def b_int(vm, args):
    v = args[0]
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return int(v)
    if isinstance(v, str):
        try:
            return int(v.strip())
        except ValueError:
            try:
                return int(float(v.strip()))
            except ValueError:
                raise ValueErr(f"مش رقم صحيح: {v!r}")
    raise TypeErr(f"int() مش صالح لـ {type_name(v)}")


@builtin("float", 1, 1)
def b_float(vm, args):
    v = args[0]
    if isinstance(v, bool):
        raise TypeErr("float() مش صالح لـ bool")
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.strip())
        except ValueError:
            raise ValueErr(f"مش رقم عشري: {v!r}")
    raise TypeErr(f"float() مش صالح لـ {type_name(v)}")


@builtin("bool", 1, 1)
def b_bool(vm, args):
    from .values import truthy
    return truthy(args[0])


@builtin("assert", 1, 2)
def b_assert(vm, args):
    from .values import truthy
    if not truthy(args[0]):
        msg = show(args[1]) if len(args) > 1 else "فشل التحقق"
        raise RuntimeErr(f"assert: {msg}")
    return True


# ---------- قوايم وخرائط ----------

@builtin("len", 1, 1)
def b_len(vm, args):
    v = args[0]
    if isinstance(v, (str, list, dict)):
        return len(v)
    raise TypeErr(f"len() مش صالح لـ {type_name(v)}")


@builtin("list", 0, 1)
def b_list(vm, args):
    if not args:
        return []
    v = args[0]
    if isinstance(v, list):
        return list(v)
    if isinstance(v, str):
        return list(v)
    if isinstance(v, dict):
        return list(v.keys())
    raise TypeErr(f"list() مش صالح لـ {type_name(v)}")


@builtin("dict", 0, 1)
def b_dict(vm, args):
    if not args:
        return {}
    v = args[0]
    if isinstance(v, dict):
        return dict(v)
    raise TypeErr(f"dict() مش صالح لـ {type_name(v)}")


@builtin("keys", 1, 1)
def b_keys(vm, args):
    return list(_map(vm, args, 0).keys())


@builtin("values", 1, 1)
def b_values(vm, args):
    return list(_map(vm, args, 0).values())


@builtin("items", 1, 1)
def b_items(vm, args):
    return [[k, v] for k, v in _map(vm, args, 0).items()]


@builtin("has", 2, 2)
def b_has(vm, args):
    m = _map(vm, args, 0)
    return args[1] in m


@builtin("get", 2, 3)
def b_get(vm, args):
    m = _map(vm, args, 0)
    if args[1] in m:
        return m[args[1]]
    if len(args) > 2:
        return args[2]
    return None


@builtin("set", 3, 3)
def b_set(vm, args):
    m = _map(vm, args, 0)
    m[args[1]] = args[2]
    return args[2]


@builtin("remove", 2, 2)
def b_remove(vm, args):
    m = _map(vm, args, 0)
    if args[1] not in m:
        raise ValueErr(f"مفتاح مش موجود: {show(args[1])}")
    del m[args[1]]
    return None


@builtin("append", 2, 2)
def b_append(vm, args):
    lst = _list(vm, args, 0)
    lst.append(args[1])
    return None


@builtin("insert", 3, 3)
def b_insert(vm, args):
    lst = _list(vm, args, 0)
    idx = _num(vm, args, 1)
    if idx < 0:
        idx += len(lst)
    lst.insert(max(0, min(idx, len(lst))), args[2])
    return None


@builtin("pop", 1, 2)
def b_pop(vm, args):
    lst = _list(vm, args, 0)
    if not lst:
        raise IndexErr("pop على قائمة فاضية")
    idx = args[1] if len(args) > 1 else -1
    if not isinstance(idx, int) or isinstance(idx, bool):
        raise TypeErr("فهرس pop لازم يكون int")
    if idx < 0:
        idx += len(lst)
    if idx < 0 or idx >= len(lst):
        raise IndexErr(f"فهرس خارج النطاق: {idx}")
    return lst.pop(idx)


@builtin("range", 1, 3)
def b_range(vm, args):
    nums = [_num(vm, args, i) for i in range(len(args))]
    if len(nums) == 1:
        start, stop, step = 0, nums[0], 1
    elif len(nums) == 2:
        start, stop, step = nums[0], nums[1], 1
    else:
        start, stop, step = nums
    if step == 0:
        raise ValueErr("خطوة range ما ينفعش تكون صفر")
    out = []
    i = start
    while (step > 0 and i < stop) or (step < 0 and i > stop):
        out.append(i)
        i += step
    return out


@builtin("sorted", 1, 1)
def b_sorted(vm, args):
    lst = _list(vm, args, 0)
    try:
        return sorted(lst)
    except TypeError:
        raise TypeErr("لا يمكن ترتيب عناصر من أنواع مختلفة")


@builtin("sum", 1, 1)
def b_sum(vm, args):
    lst = _list(vm, args, 0)
    total = 0
    for x in lst:
        if not is_number(x):
            raise TypeErr(f"sum() لقى عنصر من نوع {type_name(x)}")
        total += x
    return total


@builtin("min", 1, 2)
def b_min(vm, args):
    return _minmax(vm, args, True)


@builtin("max", 1, 2)
def b_max(vm, args):
    return _minmax(vm, args, False)


def _minmax(vm, args, want_min):
    if len(args) == 2:
        lst = _list(vm, args, 1)
    else:
        lst = _list(vm, args, 0)
    if not lst:
        raise ValueErr("قائمة فاضية")
    try:
        return min(lst) if want_min else max(lst)
    except TypeError:
        raise TypeErr("لا يمكن المقارنة بين أنواع مختلفة")


@builtin("map", 2, 2)
def b_map(vm, args):
    fn = _need(vm, args, 0, "fn", "map")
    lst = _list(vm, args, 1)
    return [_call_closure(vm, fn, [x]) for x in lst]


@builtin("filter", 2, 2)
def b_filter(vm, args):
    fn = _need(vm, args, 0, "fn", "filter")
    lst = _list(vm, args, 1)
    out = []
    for x in lst:
        keep = vm.call_function(fn, [x])
        if keep is True or keep not in (0, "", None, False, [], {}):
            out.append(x)
    return out


@builtin("reduce", 3, 3)
def b_reduce(vm, args):
    fn = _need(vm, args, 0, "fn", "reduce")
    lst = _list(vm, args, 1)
    acc = args[2]
    for x in lst:
        acc = _call_closure(vm, fn, [acc, x])
    return acc


def _call_closure(vm, fn, args):
    """استدعاء دالة مستخدم من داخل دالة أصلية."""
    return vm.call_function(fn, args)


# ---------- نصوص ----------

@builtin("upper", 1, 1)
def b_upper(vm, args):
    return _str(vm, args, 0).upper()


@builtin("lower", 1, 1)
def b_lower(vm, args):
    return _str(vm, args, 0).lower()


@builtin("trim", 1, 1)
def b_trim(vm, args):
    return _str(vm, args, 0).strip()


@builtin("replace", 3, 3)
def b_replace(vm, args):
    return _str(vm, args, 0).replace(_str(vm, args, 1), _str(vm, args, 2))


@builtin("split", 1, 2)
def b_split(vm, args):
    s = _str(vm, args, 0)
    if len(args) > 1:
        return s.split(_str(vm, args, 1))
    return s.split()


@builtin("join", 2, 2)
def b_join(vm, args):
    lst = _list(vm, args, 0)
    sep = _str(vm, args, 1)
    for x in lst:
        if not isinstance(x, str):
            raise TypeErr(f"join() لقى عنصر من نوع {type_name(x)}")
    return sep.join(lst)


@builtin("contains", 2, 2)
def b_contains(vm, args):
    if isinstance(args[0], str):
        return _str(vm, args, 1) in args[0]
    if isinstance(args[0], list):
        return args[1] in args[0]
    if isinstance(args[0], dict):
        return args[1] in args[0]
    raise TypeErr(f"contains() مش صالح لـ {type_name(args[0])}")


@builtin("starts", 2, 2)
def b_starts(vm, args):
    return _str(vm, args, 0).startswith(_str(vm, args, 1))


@builtin("ends", 2, 2)
def b_ends(vm, args):
    return _str(vm, args, 0).endswith(_str(vm, args, 1))


@builtin("find", 2, 2)
def b_find(vm, args):
    return _str(vm, args, 0).find(_str(vm, args, 1))


@builtin("repeat", 2, 2)
def b_repeat(vm, args):
    return _str(vm, args, 0) * _num(vm, args, 1)


@builtin("ord", 1, 1)
def b_ord(vm, args):
    s = _str(vm, args, 0)
    if len(s) != 1:
        raise ValueErr("ord() محتاج حرف واحد بس")
    return ord(s)


@builtin("chr", 1, 1)
def b_chr(vm, args):
    n = _num(vm, args, 0)
    try:
        return chr(int(n))
    except (ValueError, OverflowError):
        raise ValueErr(f"رقم حرف غير صالح: {n}")


# ---------- رياضيات ----------

@builtin("abs", 1, 1)
def b_abs(vm, args):
    v = _num(vm, args, 0)
    return abs(v)


@builtin("round", 1, 2)
def b_round(vm, args):
    v = _num(vm, args, 0)
    if len(args) > 1:
        return round(v, int(_num(vm, args, 1)))
    return round(v)


@builtin("sqrt", 1, 1)
def b_sqrt(vm, args):
    v = _num(vm, args, 0)
    if v < 0:
        raise ValueErr("جذر سالب مش معرّف")
    return _math.sqrt(v)


@builtin("floor", 1, 1)
def b_floor(vm, args):
    return _math.floor(_num(vm, args, 0))


@builtin("ceil", 1, 1)
def b_ceil(vm, args):
    return _math.ceil(_num(vm, args, 0))


@builtin("pow", 2, 2)
def b_pow(vm, args):
    return _num(vm, args, 0) ** _num(vm, args, 1)


@builtin("pi", 0, 0)
def b_pi(vm, args):
    return _math.pi


# ---------- وقت ----------

@builtin("now", 0, 0)
def b_now(vm, args):
    return _time.time()


@builtin("clock", 0, 0)
def b_clock(vm, args):
    return _time.process_time()


@builtin("sleep", 1, 1)
def b_sleep(vm, args):
    _time.sleep(float(_num(vm, args, 0)))
    return None


@builtin("getenv", 1, 1)
def b_getenv(vm, args):
    """بيقرأ متغير بيئة (null لو مش موجود)."""
    name = _str(vm, args, 0)
    return _os.environ.get(name)


# ---------- JSON ----------

@builtin("json_parse", 1, 1)
def b_json_parse(vm, args):
    try:
        return _json.loads(_str(vm, args, 0))
    except ValueError as e:
        raise ValueErr(f"JSON غير صالح: {e}")


@builtin("json_stringify", 1, 1)
def b_json_stringify(vm, args):
    try:
        return _json.dumps(args[0], ensure_ascii=False)
    except (TypeError, ValueError) as e:
        raise TypeErr(f"json_stringify: {e}")


# ---------- ملفات (وضع --safe بيقفل الكتابة) ----------

@builtin("file_read", 1, 1, unsafe=False)
def b_file_read(vm, args):
    path = _str(vm, args, 0)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_read_path(path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        raise IOErr(f"مش قادرين نقرا {path!r}: {e.strerror or e}")
    except UnicodeDecodeError:
        raise IOErr(f"الملف {path!r} مش نص UTF-8")


@builtin("file_write", 2, 2, unsafe=True)
def b_file_write(vm, args):
    path = _str(vm, args, 0)
    content = _str(vm, args, 1)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_write_path(path)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as e:
        raise IOErr(f"مش قادرين نكتب {path!r}: {e.strerror or e}")
    return len(content)


@builtin("file_append", 2, 2, unsafe=True)
def b_file_append(vm, args):
    path = _str(vm, args, 0)
    content = _str(vm, args, 1)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_write_path(path)
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
    except OSError as e:
        raise IOErr(f"مش قادرين نضيف {path!r}: {e.strerror or e}")
    return len(content)


@builtin("file_exists", 1, 1)
def b_file_exists(vm, args):
    path = _str(vm, args, 0)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_read_path(path)
    return _os.path.exists(path)


@builtin("file_list", 1, 1)
def b_file_list(vm, args):
    path = _str(vm, args, 0)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_read_path(path)
    try:
        return sorted(_os.listdir(path))
    except OSError as e:
        raise IOErr(f"مش قادرين نقرا المجلد {path!r}: {e.strerror or e}")


@builtin("path_join", 1, None)
def b_path_join(vm, args):
    parts = [_str(vm, args, i) for i in range(len(args))]
    return _os.path.join(*parts) if parts else ""


@builtin("path_basename", 1, 1)
def b_path_basename(vm, args):
    return _os.path.basename(_str(vm, args, 0))


@builtin("path_dirname", 1, 1)
def b_path_dirname(vm, args):
    return _os.path.dirname(_str(vm, args, 0))


@builtin("path_abs", 1, 1)
def b_path_abs(vm, args):
    return _os.path.abspath(_str(vm, args, 0))


@builtin("path_exists", 1, 1)
def b_path_exists(vm, args):
    return _os.path.exists(_str(vm, args, 0))


@builtin("path_is_file", 1, 1)
def b_path_is_file(vm, args):
    return _os.path.isfile(_str(vm, args, 0))


@builtin("path_is_dir", 1, 1)
def b_path_is_dir(vm, args):
    return _os.path.isdir(_str(vm, args, 0))


@builtin("mkdir", 1, 2, unsafe=True)
def b_mkdir(vm, args):
    path = _str(vm, args, 0)
    parents = True if len(args) < 2 else bool(args[1])
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_write_path(path)
    try:
        if parents:
            _os.makedirs(path, exist_ok=True)
        else:
            _os.mkdir(path)
    except OSError as e:
        raise IOErr(f"مش قادرين نعمل المجلد {path!r}: {e.strerror or e}")
    return path


@builtin("file_remove", 1, 1, unsafe=True)
def b_file_remove(vm, args):
    path = _str(vm, args, 0)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_write_path(path)
    try:
        if _os.path.isdir(path):
            import shutil
            shutil.rmtree(path)
        else:
            _os.remove(path)
    except OSError as e:
        raise IOErr(f"مش قادرين نمسح {path!r}: {e.strerror or e}")
    return True


@builtin("file_copy", 2, 2, unsafe=True)
def b_file_copy(vm, args):
    src = _str(vm, args, 0)
    dst = _str(vm, args, 1)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_read_path(src)
        policy.check_write_path(dst)
    try:
        import shutil
        shutil.copy2(src, dst)
    except OSError as e:
        raise IOErr(f"فشل النسخ {src!r} → {dst!r}: {e.strerror or e}")
    return dst


@builtin("csv_parse", 1, 2)
def b_csv_parse(vm, args):
    """يحول نص CSV إلى قائمة من القوائم (صفوف)."""
    import csv
    import io
    text = _str(vm, args, 0)
    delim = _str(vm, args, 1) if len(args) > 1 else ","
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    return [list(row) for row in reader]


@builtin("csv_stringify", 1, 2)
def b_csv_stringify(vm, args):
    """يحول قائمة صفوف إلى نص CSV."""
    import csv
    import io
    rows = _list(vm, args, 0)
    delim = _str(vm, args, 1) if len(args) > 1 else ","
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=delim, lineterminator="\n")
    for row in rows:
        if not isinstance(row, list):
            raise TypeErr("كل صف في csv_stringify لازم يكون قائمة")
        w.writerow([show(c) if not isinstance(c, (str, int, float, bool)) and c is not None else ("" if c is None else c) for c in row])
    return buf.getvalue()


@builtin("format_time", 0, 2)
def b_format_time(vm, args):
    """تنسيق وقت: format_time() أو format_time(ts) أو format_time(ts, fmt)."""
    import datetime
    if len(args) == 0:
        ts = _time.time()
        fmt = "%Y-%m-%d %H:%M:%S"
    elif len(args) == 1:
        if isinstance(args[0], str):
            ts = _time.time()
            fmt = args[0]
        else:
            ts = float(_num(vm, args, 0))
            fmt = "%Y-%m-%d %H:%M:%S"
    else:
        ts = float(_num(vm, args, 0))
        fmt = _str(vm, args, 1)
    try:
        return datetime.datetime.fromtimestamp(ts).strftime(fmt)
    except (ValueError, OSError, OverflowError) as e:
        raise ValueErr(f"format_time: {e}")


# ---------- شبكة (بتتقفل حسب السياسة) ----------

def _policy_redirect_handler(policy):
    """يعيد تطبيق Allowlist على كل وجهة Redirect، وليس على العنوان الأول فقط."""
    class PolicyRedirectHandler(_urlreq.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            if policy is not None:
                policy.check_http(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    return PolicyRedirectHandler()


@builtin("http_get", 1, 2, unsafe=True)
def b_http_get(vm, args):
    url = _str(vm, args, 0)
    timeout = float(args[1]) if len(args) > 1 else 20.0
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_http(url)
    try:
        opener = _urlreq.build_opener(_policy_redirect_handler(policy))
        with opener.open(url, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001 - نطبع أي خطأ شبكة كخطأ لغة
        if isinstance(e, (IOErr, RuntimeErr)):
            raise
        raise IOErr(f"فشل HTTP GET: {e}")


@builtin("http_post", 2, 3, unsafe=True)
def b_http_post(vm, args):
    url = _str(vm, args, 0)
    body = _str(vm, args, 1).encode("utf-8")
    timeout = float(args[2]) if len(args) > 2 else 20.0
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_http(url)
    try:
        req = _urlreq.Request(url, data=body, method="POST")
        opener = _urlreq.build_opener(_policy_redirect_handler(policy))
        with opener.open(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001
        if isinstance(e, (IOErr, RuntimeErr)):
            raise
        raise IOErr(f"فشل HTTP POST: {e}")


# ---------- نظام (بتتقفل حسب السياسة) ----------

@builtin("shell", 1, 2, unsafe=True)
def b_shell(vm, args):
    cmd = _str(vm, args, 0)
    timeout = float(args[1]) if len(args) > 1 else 30.0
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_shell()
    try:
        proc = _subprocess.run(cmd, shell=True, capture_output=True,
                                text=True, timeout=timeout)
    except _subprocess.TimeoutExpired:
        raise RuntimeErr("انتهت مهلة تنفيذ الأمر")
    return proc.stdout


@builtin("exec_py", 1, 1, unsafe=True)
def b_exec_py(vm, args):
    code = _str(vm, args, 0)
    policy = getattr(vm, "policy", None)
    if policy is not None:
        policy.check_exec_py()
    namespace = {"__name__": "__disarray_exec__", "__builtins__": __builtins__}
    try:
        exec(code, namespace)  # noqa: S102 - تنفيذ عام الغرض عمدًا
    except Exception as e:  # noqa: BLE001
        raise RuntimeErr(f"فشل التنفيذ: {e}")
    return namespace.get("result")


# ---------- التركيب ----------

def builtin_names():
    return tuple(sorted(REGISTRY))


def install(vm):
    """يسجّل الدوال الأصلية حسب سياسة العزل."""
    policy = getattr(vm, "policy", None)
    for name, b in REGISTRY.items():
        unsafe = getattr(b, "unsafe", False)
        if policy is not None:
            if not policy.register_builtin(name, unsafe):
                continue
        elif getattr(vm, "safe", False) and unsafe:
            continue
        vm.builtins[name] = b
    return vm