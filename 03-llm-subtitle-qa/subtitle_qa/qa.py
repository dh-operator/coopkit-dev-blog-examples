"""SRT 자막 번역 규칙 검사 (오프라인). 기본값은 한국어 자막 기준."""
from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path
from typing import List, Tuple

TIME_PATTERN = re.compile(
    r"(?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2})[,.](?P<ms>\d{3})"
    r"\s*-->\s*"
    r"(?P<h2>\d{2}):(?P<m2>\d{2}):(?P<s2>\d{2})[,.](?P<ms2>\d{3})"
)


@dataclass
class Caption:
    index: int
    start: float
    end: float
    lines: List[str]

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def _to_seconds(h: int, m: int, s: int, ms: int) -> float:
    return h * 3600 + m * 60 + s + ms / 1000.0


def parse_srt(path: Path) -> List[Caption]:
    # utf-8-sig: 메모장 등이 붙이는 BOM이 있어도 첫 큐가 사라지지 않는다.
    content = path.read_text(encoding="utf-8-sig").splitlines()
    blocks: List[List[str]] = []
    buf: List[str] = []
    for line in content:
        if line.strip() == "":
            if buf:
                blocks.append(buf)
                buf = []
        else:
            buf.append(line)
    if buf:
        blocks.append(buf)

    captions: List[Caption] = []
    for block in blocks:
        if len(block) < 2:
            continue
        try:
            idx = int(block[0].strip())
        except ValueError:
            continue
        m = TIME_PATTERN.match(block[1])
        if not m:
            continue
        g = {k: int(v) for k, v in m.groupdict().items()}
        start = _to_seconds(g["h"], g["m"], g["s"], g["ms"])
        end = _to_seconds(g["h2"], g["m2"], g["s2"], g["ms2"])
        captions.append(Caption(idx, start, end, block[2:]))
    return captions


def detect_overlaps(captions: List[Caption]) -> List[Tuple[int, int]]:
    issues: List[Tuple[int, int]] = []
    for prev, cur in zip(captions, captions[1:], strict=False):
        if cur.start < prev.end - 1e-6:
            issues.append((prev.index, cur.index))
    return issues


def weighted_len(text: str) -> float:
    """한글 등은 1자, ASCII(영문·숫자·공백·부호)는 0.5자로 센다."""
    return sum(0.5 if ch.isascii() else 1.0 for ch in text)


def detect_line_length_violations(
    captions: List[Caption], max_len: float = 16.0
) -> List[int]:
    hit: List[int] = []
    for c in captions:
        if any(weighted_len(line) > max_len for line in c.lines):
            hit.append(c.index)
    return hit


def detect_cps_violations(
    captions: List[Caption], max_cps: float = 12.0
) -> List[int]:
    hit: List[int] = []
    for c in captions:
        duration = max(c.duration, 0.001)
        cps = weighted_len("".join(c.lines)) / duration
        if cps > max_cps:
            hit.append(c.index)
    return hit


PUNCT = set(".,?!")


def _count_chars(text: str, charset: set[str]) -> int:
    return sum(1 for ch in text if ch in charset)


def check_same_count(src: List[Caption], tgt: List[Caption]) -> None:
    """큐 수가 다르면 zip이 뒤쪽을 조용히 버리므로 먼저 멈춘다."""
    if len(src) != len(tgt):
        raise ValueError(
            f"큐 수가 다릅니다: 원문 {len(src)}, 번역 {len(tgt)}"
        )


def detect_punctuation_mismatch(
    src: List[Caption], tgt: List[Caption]
) -> List[int]:
    check_same_count(src, tgt)
    hit: List[int] = []
    for s, t in zip(src, tgt, strict=True):
        if _count_chars(s.text, PUNCT) != _count_chars(t.text, PUNCT):
            hit.append(t.index)
    return hit


def detect_number_mismatch(
    src: List[Caption], tgt: List[Caption]
) -> List[int]:
    check_same_count(src, tgt)
    digits = set("0123456789")
    hit: List[int] = []
    for s, t in zip(src, tgt, strict=True):
        n_src = _count_chars(s.text, digits)
        if n_src != _count_chars(t.text, digits):
            hit.append(t.index)
    return hit


def detect_untranslated(
    src: List[Caption],
    tgt: List[Caption],
    ratio_threshold: float = 0.95,
) -> List[int]:
    check_same_count(src, tgt)
    hit: List[int] = []
    for s, t in zip(src, tgt, strict=True):
        s_norm = re.sub(r"\s+", " ", s.text.strip().lower())
        t_norm = re.sub(r"\s+", " ", t.text.strip().lower())
        ratio = SequenceMatcher(a=s_norm, b=t_norm).ratio()
        if s_norm == t_norm or ratio >= ratio_threshold:
            hit.append(t.index)
    return hit
