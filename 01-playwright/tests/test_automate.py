import csv
from pathlib import Path

import pytest

from automate import (
    add_rows_and_export,
    default_rows,
    serve_directory,
)

SITE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "site"


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


@pytest.mark.timeout(60)
def test_automation_generates_csv(tmp_path: Path):
    out_csv = tmp_path / "table.csv"
    with serve_directory(SITE_DIR) as url:
        add_rows_and_export(url, default_rows(), out_csv)

    rows = read_csv(out_csv)
    # 머리글 1 + 페이지에 원래 있던 행 1 + 추가한 행 3
    assert len(rows) == 1 + 1 + len(default_rows())
    assert rows[0] == ["이름", "이메일"]
    assert rows[-1] == ["이민준", "minjun@example.com"]


@pytest.mark.timeout(60)
def test_quote_in_name_and_prefix_email(tmp_path: Path):
    """따옴표가 든 이름, 앞부분만 같은 이메일도 올바르게 기다린다."""
    out_csv = tmp_path / "table.csv"
    rows_to_add = [
        ("홍길", "hong@example.com"),
        ("홍길동", "hong@example.com.kr"),
        ("O'Brien", "ob@example.com"),
    ]
    with serve_directory(SITE_DIR) as url:
        add_rows_and_export(url, rows_to_add, out_csv)

    rows = read_csv(out_csv)
    assert rows[1:] == [["테스트", "test@example.com"]] + [
        list(r) for r in rows_to_add
    ]
