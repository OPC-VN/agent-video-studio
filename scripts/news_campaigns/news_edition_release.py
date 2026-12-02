"""Receipt-based release simulation with a persistent, local-only provider."""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager

from news_edition import Invalid, canonical, ident, local_file, mapping, ordinary_directory, public_url, read_json, sha, text, write_json
from news_campaign_config import publication_policy
from news_edition_render import checked_package


class OutcomeUnknown(RuntimeError):
    """The sender could not tell whether the local provider accepted the request."""


@contextmanager
def edition_lock(root):
    ordinary_directory(root)
    path = root / ".edition-lock.sqlite3"
    for suffix in ("", "-journal", "-wal", "-shm"):
        name = path.name + suffix
        if os.path.lexists(root / name):
            local_file(root, name)
    db = sqlite3.connect(str(path), timeout=30, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        yield
    finally:
        db.close()


class LocalProvider:
    """Persist independent read-back receipts. This provider performs no network I/O."""

    def __init__(self, root, fail=None, mode=None):
        self.path = root / "mock-provider.json"
        self.root = root
        self.fail = fail
        self.mode = mode

    def _load(self):
        if self.path.exists() or self.path.is_symlink():
            return read_json(local_file(self.root, self.path.name))
        return {"submissions": {}, "receipts": {}, "faults": []}

    def reconcile(self, key):
        record = self._load()
        if key in record["receipts"]:
            return "verified", record["receipts"][key]
        return "absent", None

    def submit(self, key, target, digest, payload):
        record = self._load()
        if key in record["receipts"]:
            raise Invalid("stub phát hiện lần gửi trùng")
        record["submissions"][target] = 1 + record["submissions"].get(target, 0)
        simulate = target == self.fail and target not in record["faults"]
        if simulate:
            record["faults"].append(target)
        receipt = {"id": f"mock-{key[:18]}", "target": target, "package_digest": digest,
                   "url": f"https://{target.split('.')[0]}.example.invalid/{key[:18]}",
                   "payload_digest": sha(canonical(payload))}
        if not simulate or self.mode == "accepted":
            record["receipts"][key] = receipt
        write_json(self.path, record)
        if simulate:
            raise OutcomeUnknown("phản hồi stub bị gián đoạn")


def validate_approval(path, digest, group=None, plan_digest=None):
    if path is None:
        raise Invalid("cần biên nhận duyệt gói trước khi gửi")
    approval = mapping(read_json(path))
    expected = "GROUP_APPROVED" if group else "APPROVED"
    if (approval.get("state") != expected or approval.get("package_digest") != digest
        or approval.get("environment") != "simulation" or (group and approval.get("group") != group)):
        raise Invalid("duyệt không khớp hash, đích hoặc môi trường mô phỏng")
    if plan_digest is not None and approval.get("plan_digest") != plan_digest:
        raise Invalid("duyệt không khớp nội dung đăng")
    text(approval.get("reviewed_by"), 80)
    text(approval.get("decision"), 350)
    return approval


def verify_receipt(receipt, key, target, digest, payload):
    expected = {"id": f"mock-{key[:18]}", "target": target, "package_digest": digest,
                "url": f"https://{target.split('.')[0]}.example.invalid/{key[:18]}",
                "payload_digest": sha(canonical(payload))}
    if receipt != expected:
        raise Invalid("biên nhận không khớp gói hoặc đích")


def release(root, approval_path, provider_factory, group_approval=None, group=None, *, publish_plan=None):
    package, digest = checked_package(root)
    if package.get("schema_version") != 2:
        raise Invalid("gói lưu trữ cũ chưa khóa đích theo hồ sơ; dùng runtime gốc hoặc dựng lại")
    policy = publication_policy(package)
    targets = policy["targets"]
    if not targets:
        raise Invalid("hồ sơ không có đích phát hành mô phỏng")
    if policy["require_plan"] and not publish_plan:
        raise Invalid("hồ sơ này cần publish-plan.json và duyệt đủ dấu kiểm")
    plan = None
    plan_digest = None
    if publish_plan:
        plan = mapping(read_json(publish_plan))
        plan_digest = plan.get("plan_digest")
        body = {key:value for key,value in plan.items() if key != "plan_digest"}
        if plan.get("package_digest") != digest or plan_digest != sha(canonical(body)):
            raise Invalid("dữ liệu đăng không khớp dấu kiểm gói")
    approval = validate_approval(approval_path, digest, plan_digest=plan_digest)
    if group is not None:
        group = ident(group)
        validate_approval(group_approval, digest, group, plan_digest=plan_digest)
    elif group_approval is not None:
        raise Invalid("cần chỉ định Group cho duyệt riêng")
    state_path = root / "publish-state.json"
    if state_path.exists() or state_path.is_symlink():
        state = mapping(read_json(local_file(root, state_path.name)))
        if state.get("package_digest") != digest or state.get("plan_digest") != plan_digest:
            raise Invalid("sổ phát hành thuộc gói khác")
    else:
        state = {"schema_version": 1, "package_digest": digest, "state": "APPROVED",
                 "approval": approval, "targets": {}, "groups": {}}
        if plan_digest:
            state["plan_digest"] = plan_digest
        write_json(state_path, state)
    provider = provider_factory()
    links = {}
    for target in targets:
        entry = state["targets"].setdefault(target, {})
        payload = {"edition": package["edition"], "job": package["job"], "links": dict(links)}
        if target.startswith("youtube."):
            payload["artifact"] = package["artifacts"][target.split(".")[1] + ".mp4"]
            if plan:
                payload["copy"] = plan["youtube"][target.split(".")[1]]
        elif plan and target == "website":
            ids = {key: links[item].rsplit("/", 1)[-1]
                   for key, item in (("video_id", "youtube.full"), ("short_id", "youtube.short")) if item in links}
            website = {key: value for key, value in plan["website"].items() if key not in {"video_id", "short_id"}}
            payload["copy"] = {**website, **ids, "published_at": package["edition"] + "T00:00:00" + policy["utc_offset"]}
        elif plan and target == "facebook.page.reel":
            payload["copy"] = plan["facebook"]
        elif plan and target == "facebook.page.comment":
            lines = []
            if "website" in links:
                lines.append(f'Bài đầy đủ: {public_url(plan["website"]["url"])}')
            lines.extend(f"{label}: {links[item]}" for item, label in (
                ("youtube.full", "Video"), ("youtube.short", "Video ngắn")
            ) if item in links)
            payload["copy"] = {"message": "\n".join(lines)}
        key = sha(canonical([digest, target]))
        if not send(state_path, state, entry, provider, key, target, digest, payload):
            return {"state": "HOLD", "blocked_target": target, "verified": list(links)}
        links[target] = entry["receipt"]["url"]

    state["state"] = "PUBLISHED_SIMULATED"
    write_json(state_path, state)
    if group:
        entry = state["groups"].setdefault(group, {})
        key = sha(canonical([digest, "facebook.group", group]))
        payload = {"group": group, "edition": package["edition"], "caption": package["head"],
                   "links": {target: links[target] for target in ("youtube.full", "youtube.short", "website")
                             if target in links}}
        order_name = f"group-{group}.json"
        order_path = root / order_name
        order = {"environment": "simulation", "order_id": key, "package_digest": digest, **payload}
        if order_path.exists() or order_path.is_symlink():
            if read_json(local_file(root, order_name)) != order:
                raise Invalid("đơn Group có nội dung khác phiên bản đã tạo")
        else:
            write_json(order_path, order)
        if not send(state_path, state, entry, provider, key, "facebook.group", digest, payload):
            return {"state": "HOLD", "blocked_target": "facebook.group", "verified": list(links)}
    return {"state": state["state"], "verified": list(links), "group_verified": bool(group)}


def send(state_path, state, entry, provider, key, target, digest, payload):
    if entry and entry.get("key") != key:
        raise Invalid("khóa đích không khớp sổ phát hành")
    if entry.get("state") == "verified":
        verify_receipt(entry["receipt"], key, target, digest, payload)
        return True
    result, receipt = provider.reconcile(key)
    if result == "verified":
        verify_receipt(receipt, key, target, digest, payload)
        entry.update(key=key, state="verified", receipt=receipt, recovered=True)
        write_json(state_path, state)
        return True
    if result != "absent":
        entry.update(key=key, state="unknown")
        write_json(state_path, state)
        return False
    entry.update(key=key, state="sending", attempts=entry.get("attempts", 0) + 1)
    write_json(state_path, state)
    try:
        provider.submit(key, target, digest, payload)
    except OutcomeUnknown:
        entry["state"] = "unknown"
        write_json(state_path, state)
        return False
    result, receipt = provider.reconcile(key)
    if result != "verified":
        entry["state"] = "unknown"
        write_json(state_path, state)
        return False
    verify_receipt(receipt, key, target, digest, payload)
    entry.update(state="verified", receipt=receipt)
    write_json(state_path, state)
    return True
