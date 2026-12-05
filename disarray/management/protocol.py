"""Typed task protocol for explicitly enrolled, authorized endpoints.

This module intentionally does not implement a network transport, an OS agent,
process execution, persistence, stealth, or arbitrary shell commands. It only
models enrollment and signed, narrowly-scoped management task envelopes.

HMAC is used as a small standard-library prototype. A production deployment
must define secure key provisioning/rotation and preferably asymmetric device
identity (for example, mutually authenticated TLS plus per-device signatures).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import time
import uuid
from dataclasses import dataclass, replace
from typing import Any, Mapping, Optional, Set, Sequence


DEVICE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")
TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
MAX_TASK_TTL_SECONDS = 3600
MIN_KEY_BYTES = 32

TASK_CAPABILITIES = {
    "inventory.collect": "device.inventory",
    "diagnostics.collect": "device.diagnostics",
    "parental.set_schedule": "parental.schedule",
    "parental.set_app_policy": "parental.app_policy",
}


class ProtocolError(ValueError):
    """Raised when an enrollment or task envelope violates protocol policy."""


@dataclass(frozen=True)
class Enrollment:
    device_id: str
    display_name: str
    capabilities: tuple[str, ...]
    enrolled_at: int
    active: bool = True
    revoked_at: Optional[int] = None
    consent_reference: str = ""


@dataclass(frozen=True)
class TaskEnvelope:
    task_id: str
    device_id: str
    task_type: str
    payload: dict[str, Any]
    issued_at: int
    expires_at: int
    nonce: str
    signature: str

    def unsigned_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "device_id": self.device_id,
            "task_type": self.task_type,
            "payload": self.payload,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "nonce": self.nonce,
        }

    def to_dict(self) -> dict[str, Any]:
        data = self.unsigned_dict()
        data["signature"] = self.signature
        return data


def _canonical_json(data: Mapping[str, Any]) -> bytes:
    try:
        return json.dumps(
            data,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ProtocolError(f"بيانات المهمة غير قابلة للتسلسل: {exc}") from exc


def _validate_key(signing_key: bytes) -> None:
    if not isinstance(signing_key, bytes) or len(signing_key) < MIN_KEY_BYTES:
        raise ProtocolError(f"مفتاح التوقيع لازم يكون bytes بطول {MIN_KEY_BYTES} بايت على الأقل")


def _required_capability(task_type: str) -> str:
    capability = TASK_CAPABILITIES.get(task_type)
    if capability is None:
        raise ProtocolError(f"نوع مهمة غير مسموح: {task_type!r}")
    return capability


def _validate_payload(task_type: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise ProtocolError("Payload المهمة لازم يكون Map")
    result = dict(payload)

    if task_type == "inventory.collect":
        allowed = {"categories"}
        if set(result) - allowed:
            raise ProtocolError("حقول inventory.collect غير معروفة")
        categories = result.get("categories", ["os", "applications"])
        valid = {"os", "applications", "network_adapters", "security_status"}
        if (not isinstance(categories, list) or not categories
                or any(not isinstance(item, str) or item not in valid for item in categories)):
            raise ProtocolError("فئات inventory.collect غير صالحة")
        result["categories"] = categories

    elif task_type == "diagnostics.collect":
        if set(result) - {"categories", "time_window_minutes"}:
            raise ProtocolError("حقول diagnostics.collect غير معروفة")
        categories = result.get("categories", ["system"])
        valid = {"system", "application", "network"}
        if (not isinstance(categories, list) or not categories
                or any(not isinstance(item, str) or item not in valid for item in categories)):
            raise ProtocolError("فئات diagnostics.collect غير صالحة")
        window = result.get("time_window_minutes", 15)
        if not isinstance(window, int) or isinstance(window, bool) or not 1 <= window <= 1440:
            raise ProtocolError("time_window_minutes لازم يكون بين 1 و1440")
        result["categories"] = categories
        result["time_window_minutes"] = window

    elif task_type == "parental.set_schedule":
        if set(result) - {"timezone", "daily_limit_minutes", "blocked_periods"}:
            raise ProtocolError("حقول parental.set_schedule غير معروفة")
        timezone = result.get("timezone")
        limit = result.get("daily_limit_minutes")
        periods = result.get("blocked_periods", [])
        if not isinstance(timezone, str) or not timezone or len(timezone) > 64:
            raise ProtocolError("timezone لازم يكون اسم منطقة زمنية صالحًا")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 0 <= limit <= 1440:
            raise ProtocolError("daily_limit_minutes لازم يكون بين 0 و1440")
        if not isinstance(periods, list) or len(periods) > 14:
            raise ProtocolError("blocked_periods لازم تكون قائمة بحد أقصى 14 فترة")
        for period in periods:
            if (not isinstance(period, dict)
                    or set(period) != {"start", "end"}
                    or not isinstance(period["start"], str)
                    or not isinstance(period["end"], str)
                    or not TIME_RE.fullmatch(period["start"])
                    or not TIME_RE.fullmatch(period["end"])):
                raise ProtocolError("كل فترة حظر لازم تحتوي start/end بصيغة HH:MM")
        result["blocked_periods"] = periods

    elif task_type == "parental.set_app_policy":
        if set(result) != {"app_id", "action"}:
            raise ProtocolError("parental.set_app_policy يتطلب app_id وaction فقط")
        app_id, action = result["app_id"], result["action"]
        if not isinstance(app_id, str) or not app_id or len(app_id) > 256:
            raise ProtocolError("app_id غير صالح")
        if not isinstance(action, str) or action not in {"allow", "block"}:
            raise ProtocolError("action لازم تكون allow أو block")

    return result


def enroll_device(
    device_id: str,
    display_name: str,
    capabilities: Sequence[str],
    *,
    consent_granted: bool,
    consent_reference: str,
    now: Optional[int] = None,
) -> Enrollment:
    """Create an explicit enrollment record after the caller obtained consent."""
    if consent_granted is not True:
        raise ProtocolError("لا يمكن تسجيل الجهاز بدون موافقة صريحة")
    if not isinstance(device_id, str) or not DEVICE_ID_RE.fullmatch(device_id):
        raise ProtocolError("معرّف الجهاز غير صالح")
    if not isinstance(display_name, str) or not display_name.strip() or len(display_name) > 128:
        raise ProtocolError("اسم الجهاز غير صالح")
    if not isinstance(consent_reference, str) or not consent_reference.strip() or len(consent_reference) > 256:
        raise ProtocolError("مرجع الموافقة مطلوب للتدقيق")
    if not isinstance(capabilities, (list, tuple)):
        raise ProtocolError("قدرات الجهاز لازم تكون قائمة")
    allowed = set(TASK_CAPABILITIES.values())
    normalized = tuple(sorted(set(capabilities)))
    if any(capability not in allowed for capability in normalized):
        raise ProtocolError("تم طلب Capability غير معروفة")
    return Enrollment(
        device_id=device_id,
        display_name=display_name.strip(),
        capabilities=normalized,
        enrolled_at=int(time.time() if now is None else now),
        consent_reference=consent_reference.strip(),
    )


def revoke_device(enrollment: Enrollment, *, now: Optional[int] = None) -> Enrollment:
    """Return a revoked enrollment; revoked devices cannot receive/verify tasks."""
    if not isinstance(enrollment, Enrollment):
        raise ProtocolError("Enrollment غير صالح")
    return replace(enrollment, active=False,
                   revoked_at=int(time.time() if now is None else now))


def issue_task(
    enrollment: Enrollment,
    task_type: str,
    payload: Mapping[str, Any],
    signing_key: bytes,
    *,
    ttl_seconds: int = 300,
    now: Optional[int] = None,
) -> TaskEnvelope:
    """Create a signed, time-limited task for an enrolled device."""
    _validate_key(signing_key)
    if not isinstance(enrollment, Enrollment) or not enrollment.active:
        raise ProtocolError("الجهاز غير مسجل أو تم إلغاء تسجيله")
    capability = _required_capability(task_type)
    if capability not in enrollment.capabilities:
        raise ProtocolError(f"الجهاز لا يملك الصلاحية المطلوبة: {capability}")
    if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or not 1 <= ttl_seconds <= MAX_TASK_TTL_SECONDS:
        raise ProtocolError(f"مدة المهمة لازم تكون بين 1 و{MAX_TASK_TTL_SECONDS} ثانية")
    normalized_payload = _validate_payload(task_type, payload)
    issued_at = int(time.time() if now is None else now)
    unsigned = {
        "task_id": uuid.uuid4().hex,
        "device_id": enrollment.device_id,
        "task_type": task_type,
        "payload": normalized_payload,
        "issued_at": issued_at,
        "expires_at": issued_at + ttl_seconds,
        "nonce": secrets.token_urlsafe(24),
    }
    signature = hmac.new(signing_key, _canonical_json(unsigned), hashlib.sha256).hexdigest()
    return TaskEnvelope(**unsigned, signature=signature)


def verify_task(
    task: TaskEnvelope,
    enrollment: Enrollment,
    signing_key: bytes,
    *,
    expected_device_id: str,
    seen_nonces: Optional[Set[str]] = None,
    now: Optional[int] = None,
) -> None:
    """Verify target, enrollment, capability, expiry, schema, signature and replay."""
    _validate_key(signing_key)
    if not isinstance(task, TaskEnvelope):
        raise ProtocolError("Task envelope غير صالح")
    if not isinstance(enrollment, Enrollment) or not enrollment.active:
        raise ProtocolError("الجهاز غير مسجل أو تم إلغاء تسجيله")
    if task.device_id != expected_device_id or task.device_id != enrollment.device_id:
        raise ProtocolError("المهمة موجهة إلى جهاز آخر")
    capability = _required_capability(task.task_type)
    if capability not in enrollment.capabilities:
        raise ProtocolError("الجهاز لا يملك صلاحية تنفيذ هذه المهمة")
    _validate_payload(task.task_type, task.payload)
    current = int(time.time() if now is None else now)
    if not isinstance(task.issued_at, int) or not isinstance(task.expires_at, int):
        raise ProtocolError("توقيت المهمة غير صالح")
    if task.issued_at > current + 30 or task.expires_at <= current:
        raise ProtocolError("المهمة لم تبدأ بعد أو انتهت صلاحيتها")
    if task.expires_at <= task.issued_at or task.expires_at - task.issued_at > MAX_TASK_TTL_SECONDS:
        raise ProtocolError("مدة صلاحية المهمة غير مقبولة")
    if not isinstance(task.nonce, str) or not task.nonce or not isinstance(task.signature, str):
        raise ProtocolError("بيانات التوقيع/nonce غير صالحة")
    expected = hmac.new(signing_key, _canonical_json(task.unsigned_dict()), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, task.signature):
        raise ProtocolError("توقيع المهمة غير صحيح")
    if seen_nonces is not None:
        if task.nonce in seen_nonces:
            raise ProtocolError("تم رفض مهمة مكررة (Replay)")
        seen_nonces.add(task.nonce)