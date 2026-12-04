from pathlib import Path

import pytest

from subtitle_qa.qa import (
    detect_cps_violations,
    detect_line_length_violations,
    detect_number_mismatch,
    detect_overlaps,
    detect_punctuation_mismatch,
    detect_untranslated,
    parse_srt,
    weighted_len,
)

FIX = Path(__file__).resolve().parents[1] / "fixtures"


def load():
    src = parse_srt(FIX / "source.en.srt")
    return src, parse_srt(FIX / "target.ko.srt")


def test_exact_results_on_fixtures():
    src, tgt = load()
    assert len(src) == 4 and len(tgt) == 4
    assert detect_overlaps(tgt) == [(3, 4)]
    # 기본값: 한 줄 16자
    assert detect_line_length_violations(tgt) == [3]
    # 영어 기준 42자로 바꾸면 한국어 3번 큐도 통과한다
    assert detect_line_length_violations(tgt, max_len=42) == []
    # 기본값: 초당 12자 -> 위반 없음, 기준을 10자로 낮추면 3번 큐
    assert detect_cps_violations(tgt) == []
    assert detect_cps_violations(tgt, max_cps=9.0) == [3]
    assert detect_punctuation_mismatch(src, tgt) == []
    assert detect_number_mismatch(src, tgt) == []
    assert detect_untranslated(src, tgt) == [4]


def test_number_and_punctuation_mismatch_are_detected(tmp_path):
    def write(name, text):
        p = tmp_path / name
        p.write_text(text, encoding="utf-8")
        return parse_srt(p)

    src = write(
        "s.srt",
        "1\n00:00:01,000 --> 00:00:03,000\nIt is 123.\n\n"
        "2\n00:00:04,000 --> 00:00:06,000\nReally?\n",
    )
    tgt = write(
        "t.srt",
        "1\n00:00:01,000 --> 00:00:03,000\n12입니다.\n\n"
        "2\n00:00:04,000 --> 00:00:06,000\n정말요\n",
    )
    assert detect_number_mismatch(src, tgt) == [1]
    assert detect_punctuation_mismatch(src, tgt) == [2]


def test_bom_does_not_drop_first_cue(tmp_path):
    p = tmp_path / "bom.srt"
    p.write_text(
        "1\n00:00:01,000 --> 00:00:03,000\nHello\n\n"
        "2\n00:00:04,000 --> 00:00:05,000\nWorld\n",
        encoding="utf-8-sig",
    )
    assert [c.index for c in parse_srt(p)] == [1, 2]


def test_dot_milliseconds_are_accepted(tmp_path):
    p = tmp_path / "dot.srt"
    p.write_text(
        "1\n00:00:01.000 --> 00:00:02.500\nHi\n",
        encoding="utf-8",
    )
    assert [c.end for c in parse_srt(p)] == [2.5]


def test_count_mismatch_is_loud():
    src, tgt = load()
    for fn in (
        detect_untranslated,
        detect_number_mismatch,
        detect_punctuation_mismatch,
    ):
        with pytest.raises(ValueError):
            fn(src, tgt[:3])


def test_weighted_len_hangul_vs_ascii():
    assert weighted_len("안녕하세요") == 5.0
    assert weighted_len("Hello 123!") == 5.0
