import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from click.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from gmail_labels import (  # noqa: E402
    Msg,
    chunks,
    classify,
    ensure_labels,
    list_unread,
    load_fixture,
    run,
)

FIXTURE = ROOT / "fixtures" / "sample_messages.json"


def fake_service():
    """Gmail 서비스 객체를 흉내 내는 mock. 네트워크는 쓰지 않는다."""
    s = MagicMock()
    s.users().messages().list().execute.side_effect = [
        {
            "messages": [{"id": "m1"}, {"id": "m2"}],
            "nextPageToken": "t",
        },
        {"messages": [{"id": "m3"}]},
    ]
    meta = {
        "m1": ("[공지] 연말 휴무", "hr@example.com"),
        "m2": ("Your receipt", "billing@shop.example"),
        "m3": ("Company Newsletter", "news@newsletter.example"),
    }

    def get(userId, id, format, metadataHeaders):
        subject, sender = meta[id]
        r = MagicMock()
        r.execute.return_value = {
            "id": id,
            "payload": {
                "headers": [
                    {"name": "Subject", "value": subject},
                    {"name": "From", "value": sender},
                ]
            },
        }
        return r

    s.users().messages().get = get
    s.users().labels().list().execute.return_value = {
        "labels": [{"name": "auto/NOTICE", "id": "L1"}]
    }
    s.users().labels().create().execute.return_value = {"id": "NEW"}
    return s


def test_rules_priority():
    # 예전 규칙은 "notice" 부분 일치라 아래 첫 줄이 NOTICE가 됐다.
    msg = Msg("1", "Invoice notice", "billing@x.com")
    assert classify(msg) == "BILLING"
    msg = Msg("2", "Your invoice", "news@shop.com")
    assert classify(msg) == "BILLING"
    assert classify(Msg("3", "hi", "breaking.news@x.com")) is None
    assert classify(Msg("4", "[공지] 점검", "a@b.c")) == "NOTICE"
    msg = Msg("5", "[Notice] maintenance", "a@b.c")
    assert classify(msg) == "NOTICE"
    msg = Msg("6", "소식", "Daily <news@a.com>")
    assert classify(msg) == "NEWSLETTER"


def test_fixture_is_classified():
    got = {m.id: classify(m) for m in load_fixture(FIXTURE)}
    expect = {"m1": "NOTICE", "m2": "BILLING", "m3": "NEWSLETTER"}
    assert got == expect


def test_list_unread_paginates_and_reads_headers():
    msgs = list_unread(fake_service())
    assert [m.id for m in msgs] == ["m1", "m2", "m3"]
    assert msgs[0].subject.startswith("[공지]")


def test_dry_run_does_not_modify():
    s = fake_service()
    s.users().labels().create.reset_mock()  # 준비 단계의 호출 기록 제거
    plan = run(s, list_unread(s), apply=False)
    expect = {
        "NOTICE": ["m1"],
        "BILLING": ["m2"],
        "NEWSLETTER": ["m3"],
    }
    assert plan == expect
    s.users().messages().batchModify.assert_not_called()
    s.users().labels().create.assert_not_called()


def test_apply_uses_label_ids_not_names():
    s = fake_service()
    run(s, list_unread(s), apply=True)
    calls = s.users().messages().batchModify.call_args_list
    bodies = [c.kwargs["body"] for c in calls]
    notice = {
        "ids": ["m1"],
        "addLabelIds": ["L1"],
        "removeLabelIds": [],
    }
    assert notice in bodies
    billing = {
        "ids": ["m2"],
        "addLabelIds": ["NEW"],
        "removeLabelIds": [],
    }
    assert billing in bodies


def test_ensure_labels_maps_names_to_ids():
    ids = ensure_labels(fake_service(), ["NOTICE"])
    assert ids == {"NOTICE": "L1"}


def test_chunks_respect_1000_limit():
    sizes = [len(c) for c in chunks([str(i) for i in range(2500)])]
    assert sizes == [1000, 1000, 500]


def test_cli_fixture_dry_run():
    from cli import main

    result = CliRunner().invoke(main, ["--fixture", str(FIXTURE)])
    assert result.exit_code == 0, result.output
    assert "NOTICE\t1\tm1" in result.output
    assert "dry-run" in result.output


def test_cli_rejects_apply_without_live():
    from cli import main

    args = ["--fixture", str(FIXTURE), "--apply"]
    result = CliRunner().invoke(main, args)
    assert result.exit_code != 0


def test_auth_fails_cleanly_without_files(tmp_path):
    """토큰·클라이언트 파일이 없으면 네트워크 호출 없이 바로 실패한다."""
    from auth import get_service

    with pytest.raises(FileNotFoundError):
        token = tmp_path / "t.json"
        secrets = tmp_path / "c.json"
        get_service(str(token), str(secrets))
