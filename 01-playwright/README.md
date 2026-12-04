# 01 - Playwright로 로컬 정적 페이지 자동화

외부 서비스·로그인 없이, 내 컴퓨터에서 서빙하는 정적 HTML 페이지를
Python Playwright로 조작하는 예제입니다.

## 하는 일
- 폼에 여러 건을 입력해 표에 행을 추가
- 최종 표를 CSV로 저장

## 실행해 본 것
- `pytest`가 headless Chromium을 띄워 로컬 페이지를 조작하고 CSV를
  만드는 것까지 확인했습니다. 결과는 `../VERIFICATION.md`에 있습니다.
- 다운로드(`page.expect_download()`)와 로그인 상태 저장
  (`storage_state`)은 이 예제에 없고 실행하지 않았습니다.

## 설치
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m playwright install chromium
# 리눅스에서 시스템 라이브러리가 부족하면(관리자 권한 필요):
# python3 -m playwright install --with-deps chromium
```

## 테스트와 직접 실행
```bash
python3 -m pytest -q
python3 automate.py --csv out.csv
```

## 구성
- `fixtures/site/index.html`: 테스트용 정적 페이지
- `automate.py`: 자동화 스크립트(CSV 저장)
- `tests/test_automate.py`: 실제 브라우저로 동작을 확인하는 테스트
