from pathlib import Path

import click

from .qa import (
    detect_cps_violations,
    detect_line_length_violations,
    detect_number_mismatch,
    detect_overlaps,
    detect_punctuation_mismatch,
    detect_untranslated,
    parse_srt,
)


@click.command()
@click.option(
    "--src",
    "src_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
)
@click.option(
    "--tgt",
    "tgt_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
)
def main(src_path: Path, tgt_path: Path):
    """원문·번역 SRT를 읽어 규칙 검사 결과(큐 번호)를 출력한다."""
    src = parse_srt(src_path)
    tgt = parse_srt(tgt_path)
    click.echo(f"captions: src={len(src)} tgt={len(tgt)}")
    click.echo(f"overlaps: {detect_overlaps(tgt)}")
    click.echo(f"line_len: {detect_line_length_violations(tgt)}")
    click.echo(f"cps: {detect_cps_violations(tgt)}")
    try:
        click.echo(f"punct: {detect_punctuation_mismatch(src, tgt)}")
        click.echo(f"numbers: {detect_number_mismatch(src, tgt)}")
        click.echo(f"untranslated: {detect_untranslated(src, tgt)}")
    except ValueError as e:
        raise click.ClickException(str(e)) from e


if __name__ == "__main__":
    main()
