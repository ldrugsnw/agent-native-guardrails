# Agent Native Guardrails

TypeSafe Jev에 텍스트와 예·아니요로 답할 수 있는 조건을 보내고,
[Noul](https://docs.typesafe.ai/primitives/noul)이 반환한 ‘예’의 확률로 통과 여부를 판단합니다.

## 설치와 테스트

Python 3.11 이상과 [uv](https://docs.astral.sh/uv/)가 필요합니다.
저장소 루트에서 실행하세요. 테스트는 HTTP 요청을 Mock으로 대체하므로 키나 API 비용이 필요 없습니다.

```bash
uv sync --locked
uv run pytest -q
```

## 직접 실행

프로젝트 루트의 `.env` 파일에 발급받은 키를 입력하세요. 이 파일은 Git에서 제외됩니다.

```dotenv
TYPESAFE_API_KEY=발급받은_API_KEY
```

[example.py](example.py)는 TCP와 UDP에 대한 설명을 다섯 조건으로 검증합니다. 실행하면 TypeSafe에 **요청 1건이 전송되며 비용이 발생할 수 있습니다**.

```bash
uv run --env-file .env python example.py
```

## 결과와 오류

- `ValidationResult`는 읽기 전용 dataclass입니다. `probability`는 0~1 사이의 float이고, `valid`는 확률이 임계값 이상이면 `True`입니다. 기본 임계값은 0.8입니다.
- 임계값 미달은 정상 결과이며 `valid=False`로 반환됩니다.
- 키가 없거나 임계값이 0~1 범위를 벗어나면 `ValueError`가 발생합니다.
- 네트워크 오류, HTTP 오류, 잘못된 응답은 패키지에서 가져올 수 있는 `JevAPIError`로 처리하세요. HTTPX의 각 네트워크 단계에 10초 타임아웃을 적용하며 재시도하지 않습니다.

[TypeSafe API 예제](https://docs.typesafe.ai/introduction/quickstart)에 따라
`jev-latest` 모델을 사용합니다. 모델 업데이트에 따라 확률이 달라질 수 있습니다.
외부 자료를 조회해 사실을 확인하는 기능은 없습니다.

## 실험 기록

- [001. Jev를 이용한 자연어 검증](docs/experiments/001-semantic-validation.md)
