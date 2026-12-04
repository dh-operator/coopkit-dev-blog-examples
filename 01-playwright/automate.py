"""로컬 정적 페이지에 행을 추가하고 표를 CSV로 저장한다."""
import csv
import functools
import http.server
import socketserver
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import List, Tuple

import click
from playwright.sync_api import expect, sync_playwright

Row = Tuple[str, str]


@contextmanager
def serve_directory(directory: Path, port: int = 0):
    """127.0.0.1에서 directory를 서빙한다. port=0이면 빈 포트 자동."""
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(directory),
    )
    addr = ("127.0.0.1", port)
    with socketserver.TCPServer(addr, handler) as httpd:
        thread = threading.Thread(
            target=httpd.serve_forever, daemon=True
        )
        thread.start()
        try:
            host, real_port = httpd.server_address[:2]
            yield f"http://{host}:{real_port}/index.html"
        finally:
            httpd.shutdown()
            thread.join(timeout=5)


def add_rows_and_export(
    base_url: str, rows_to_add: List[Row], csv_path: Path
) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(base_url)

            for name, email in rows_to_add:
                page.get_by_label("이름").fill(name)
                page.get_by_label("이메일").fill(email)
                page.get_by_role("button", name="추가").click()
                # 방금 넣은 이메일 셀이 보일 때까지 자동 대기
                cell = page.get_by_role(
                    "cell", name=email, exact=True
                )
                expect(cell).to_be_visible()

            headers = [
                t.strip()
                for t in page.locator("thead th").all_inner_texts()
            ]
            data_rows = []
            for row in page.locator("tbody tr").all():
                cells = row.locator("td").all_inner_texts()
                data_rows.append([c.strip() for c in cells])
        finally:
            browser.close()

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data_rows)


def default_rows() -> List[Row]:
    return [
        ("홍길동", "hong@example.com"),
        ("김서연", "seoyeon@example.com"),
        ("이민준", "minjun@example.com"),
    ]


@click.command()
@click.option(
    "--csv",
    "csv_out",
    type=click.Path(dir_okay=False, path_type=Path),
    default=Path("out.csv"),
)
def main(csv_out: Path):
    """폼 입력 -> 표 갱신 -> CSV 저장을 로컬 페이지에서 수행한다."""
    site_dir = Path(__file__).parent / "fixtures" / "site"
    with serve_directory(site_dir) as url:
        add_rows_and_export(url, default_rows(), csv_out)
    click.echo(f"CSV written: {csv_out}")


if __name__ == "__main__":
    main()
