# 02 - Gmail 라벨 분류 (mock 테스트 + dry-run)

읽지 않은 메일을 조회해 제목·발신자 규칙으로 분류하고, 라벨을 붙이는
최소 예제입니다. **실제 Gmail 계정으로는 실행해 보지 않았습니다.**
테스트는 mock(가짜 서비스 객체)과 로컬 샘플 JSON만 씁니다.

## 코드
- `gmail_labels.py`: 규칙(`classify`), 조회(`list_unread`), 라벨 이름→ID
  (`ensure_labels`), 적용(`run`, 기본 dry-run)
- `auth.py`: `credentials.json` → `token.json`(공식 퀵스타트 방식)
- `cli.py`: `--fixture`(오프라인 계획 출력) / `--live`(실제 조회) / `--apply`
- `fixtures/sample_messages.json`: 테스트용 샘플 메일 3통

## 권한 범위 주의
- 범위는 `gmail.modify`입니다. Google은 이 범위를 restricted로 분류하며,
  메일 읽기·작성·**발송**을 포함합니다(영구 삭제만 제외).
  토큰 파일(`token.json`)이 곧 메일 계정 접근 권한이니 공유하지 마세요.
- 동의 화면이 “외부 + 테스트” 상태면 리프레시 토큰이 7일 뒤 만료됩니다.
  `invalid_grant`가 나오면 `token.json`을 지우고 다시 동의하세요.
- `credentials.json`, `token.json`은 Git에 올리지 않습니다(`.gitignore`에 있음).

## 설치와 테스트
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m pytest -q
```

## 실행
```bash
# 오프라인: 샘플 파일로 어떤 라벨이 붙을지만 출력
python3 cli.py --fixture fixtures/sample_messages.json

# 실제 Gmail (처음 실행 시 브라우저 동의 창). 기본은 계획만 출력
python3 cli.py --live
# 계획을 확인한 뒤에만:
python3 cli.py --live --apply
```
환경 변수(선택): `GOOGLE_TOKEN_PATH`, `GOOGLE_CLIENT_SECRETS`.
