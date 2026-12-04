"""메일 분류 규칙 -> 라벨 ID -> batchModify. 기본은 dry-run."""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional

# gmail.modify: 읽기·작성·발송 포함(영구 삭제만 제외), restricted 범위
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]
BATCH_LIMIT = 1000  # users.messages.batchModify의 ids 상한


@dataclass
class Msg:
    id: str
    subject: str = ""
    sender: str = ""


def classify(msg: Msg) -> Optional[str]:
    """위에서부터 먼저 맞는 규칙의 라벨 이름을 돌려준다."""
    subject, sender = msg.subject.lower(), msg.sender.lower()
    if "[공지]" in subject or "[notice]" in subject:
        return "NOTICE"
    if any(k in subject for k in ("invoice", "receipt", "영수증")):
        return "BILLING"
    if "newsletter" in sender:
        return "NEWSLETTER"
    if sender.startswith("news@") or "<news@" in sender:
        return "NEWSLETTER"
    return None


def to_msg(item: Dict) -> Msg:
    """Gmail 응답(payload.headers)에서 제목·발신자만 꺼낸다."""
    headers = item.get("payload", {}).get("headers", [])
    h = {x["name"].lower(): x["value"] for x in headers}
    return Msg(item["id"], h.get("subject", ""), h.get("from", ""))


def load_fixture(path: Path) -> List[Msg]:
    """테스트용 샘플 JSON(Gmail 응답 모양)을 Msg 목록으로 읽는다."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return [to_msg(item) for item in items]


def list_unread(
    service, query: str = "is:unread in:inbox", limit: int = 100
) -> List[Msg]:
    """users.messages.list로 ID를 모은 뒤, 헤더만 가져온다."""
    api = service.users().messages()
    ids: List[str] = []
    token = None
    while len(ids) < limit:
        resp = api.list(
            userId="me",
            q=query,
            maxResults=min(100, limit - len(ids)),
            pageToken=token,
        ).execute()
        ids += [m["id"] for m in resp.get("messages", [])]
        token = resp.get("nextPageToken")
        if not token:
            break
    out: List[Msg] = []
    for mid in ids:
        m = api.get(
            userId="me",
            id=mid,
            format="metadata",
            metadataHeaders=["Subject", "From"],
        ).execute()
        out.append(to_msg(m))
    return out


def ensure_labels(
    service, names: Iterable[str], prefix: str = "auto/"
) -> Dict[str, str]:
    """라벨 이름 -> 라벨 ID. 없으면 만든다.

    batchModify는 이름이 아니라 ID를 받기 때문에 필요하다.
    """
    labels = service.users().labels()
    found = labels.list(userId="me").execute().get("labels", [])
    existing = {x["name"]: x["id"] for x in found}
    ids: Dict[str, str] = {}
    for n in names:
        full = prefix + n
        if full not in existing:
            body = {"name": full}
            made = labels.create(userId="me", body=body).execute()
            existing[full] = made["id"]
        ids[n] = existing[full]
    return ids


def chunks(
    items: List[str], size: int = BATCH_LIMIT
) -> Iterator[List[str]]:
    for i in range(0, len(items), size):
        yield items[i:i + size]


def build_batch_modify_body(
    add_label_id: str, ids: List[str]
) -> Dict:
    return {
        "ids": ids,
        "addLabelIds": [add_label_id],
        "removeLabelIds": [],
    }


def run(
    service,
    messages: List[Msg],
    apply: bool = False,
    prefix: str = "auto/",
) -> Dict[str, List[str]]:
    plan: Dict[str, List[str]] = defaultdict(list)
    for m in messages:
        label = classify(m)
        if label:
            plan[label].append(m.id)
    if not apply:  # dry-run: 아무것도 바꾸지 않고 계획만 돌려준다
        return dict(plan)
    label_ids = ensure_labels(service, plan.keys(), prefix)
    for name, ids in plan.items():
        for part in chunks(ids):
            body = build_batch_modify_body(label_ids[name], part)
            service.users().messages().batchModify(
                userId="me", body=body
            ).execute()
    return dict(plan)
