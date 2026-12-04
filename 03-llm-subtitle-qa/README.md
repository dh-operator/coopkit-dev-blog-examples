# 03 - SRT 자막 번역 QA (오프라인 규칙 검사)

SRT 자막의 번역을 오프라인에서 점검하는 작은 도구입니다. **LLM 호출
코드는 들어 있지 않습니다.** `prompts/review_prompt_example.txt`는
LLM에 맡길 항목과 출력 형식을 보여 주는 서식 예시일 뿐, 어떤 모델에서도
검증하지 않았습니다.

## 검사 항목과 기본값
- 타이밍 겹침
- 한 줄 길이: 기본 16자, 읽기 속도: 기본 초당 12자 (한국어 자막 기준.
  Netflix Korean Timed Text Style Guide를 참고한 시작값이며 모든 작업의
  공식 기준이 아닙니다. 의뢰처 지침이 우선입니다.)
- 글자 수는 `weighted_len()`으로 셉니다. 한글 등은 1자, ASCII(영문·숫자·
  공백·부호)는 0.5자입니다. 숫자를 0.5자로 세는 것은 이 예제의 가정이며
  (가이드는 영문·공백·부호만 명시), `…` `“”` 같은 비ASCII 부호는 1자로
  셉니다.
- 숫자·문장 부호 개수 불일치(원문-번역 비교), 미번역(원문과 거의 동일)
- 원문과 번역의 큐 수가 다르면 `ValueError`로 멈춥니다.
- SRT는 `utf-8-sig`로 읽어 BOM이 있어도 첫 큐가 사라지지 않습니다.

## 설치와 테스트 (Python 3.10+)
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m pytest -q
```

## 실행
```bash
python3 -m subtitle_qa.qa_cli --src fixtures/source.en.srt \
  --tgt fixtures/target.ko.srt
```

## 구성
- `subtitle_qa/qa.py`: SRT 파싱과 규칙 검사
- `subtitle_qa/qa_cli.py`: 명령줄 도구
- `fixtures/*.srt`: 테스트용 샘플(번역 3번 큐는 길이 초과, 4번 큐는 미번역,
  3-4번 큐는 시간이 겹치도록 일부러 만든 것)
- `prompts/review_prompt_example.txt`: LLM 프롬프트 서식 예시(미검증)
