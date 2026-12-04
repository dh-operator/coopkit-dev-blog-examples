"""분류 계획 출력(기본) 또는 적용. 실제 Gmail 호출은 --live일 때만."""
from pathlib import Path
from typing import Optional

import click

from gmail_labels import list_unread, load_fixture, run


@click.command()
@click.option(
    "--fixture",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="테스트용 샘플 JSON으로 오프라인 dry-run",
)
@click.option("--live", is_flag=True, help="실제 Gmail 계정을 조회")
@click.option(
    "--apply", "do_apply", is_flag=True, help="--live와 함께: 라벨 적용"
)
@click.option(
    "--query", default="is:unread in:inbox", show_default=True
)
@click.option("--limit", default=100, show_default=True)
def main(
    fixture: Optional[Path],
    live: bool,
    do_apply: bool,
    query: str,
    limit: int,
):
    if bool(fixture) == live:
        raise click.UsageError("--fixture 또는 --live 중 하나만 고르세요.")
    if do_apply and not live:
        raise click.UsageError("--apply는 --live와 함께만 씁니다.")
    if fixture:
        plan = run(None, load_fixture(fixture), apply=False)
    else:
        from auth import get_service  # 실제 호출 경로에서만 불러온다

        service = get_service()
        msgs = list_unread(service, query, limit)
        plan = run(service, msgs, apply=do_apply)
    for label, ids in plan.items():
        click.echo(f"{label}\t{len(ids)}\t{','.join(ids)}")
    if not plan:
        click.echo("분류된 메일 없음")
    if not do_apply:
        click.echo("(dry-run: 변경 없음)")


if __name__ == "__main__":
    main()
