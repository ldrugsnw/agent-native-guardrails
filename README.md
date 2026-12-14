# Agent Native Guardrails

Agent Native Guardrails는 LLM 및 에이전트의 출력을 검증하고, 그 결과를 다음 애플리케이션 로직에서 바로 활용할 수 있도록 하는 경량 Python 라이브러리를 목표로 합니다.

특정 LLM이나 검증 모델에 종속되지 않는 공통 검증 인터페이스를 지향합니다.
현재는 첫 번째 의미 검증 백엔드로 TypeSafe Jev를 사용해, 자연어 조건에 대한
[Noul](https://docs.typesafe.ai/primitives/noul) 확률을 기반으로 통과 여부를 판단합니다.

## 프로젝트 방향

```text
LLM / Agent / Workflow Block A
              │
              ▼
     Validation Layer
   (Schema · Rules · Semantics)
              │
              ▼
       Validation Result
              │
              ▼
  Application / Workflow Block B
```

검증 가능한 규칙에는 일반 코드를 우선 사용하고, 의미적 판단이 필요한 경우에만 AI 모델을 활용하는 방향을 지향합니다.
검증과 실행 정책을 분리하고, 에이전트도 구조화된 검증 결과를 활용할 수 있도록 설계하는 것이 목표입니다.

## 로드맵

### 현재 구현 (v0.1)

- [x] Jev 기반 자연어 의미 검증
- [x] 단일 조건 및 다중 조건 검증 (`validate`, `validate_many`)
- [x] 임계값 기반 판정 및 구조화된 결과 반환
- [x] Mock 기반 테스트와 실제 API 실험 기록

### 다음 단계

- [ ] 검증 조건별 임계값 및 결과 집계
- [ ] JSON 파싱, 스키마 및 사용자 정의 규칙 검증
- [ ] 검증기별 공통 인터페이스와 조합 가능한 검증 구조
- [ ] Jev 외 Decision Model, LLM Judge 등의 교체 가능한 검증 백엔드
- [ ] 검증 실패 원인 및 구조화된 오류 정보 반환

### 장기 탐구 방향

- [ ] 검증 결과에 따른 재생성, 재시도, Fallback 정책 연계
- [ ] 에이전트가 선언적으로 검증 조건을 정의하고 실행할 수 있는 인터페이스
- [ ] Tool Calling 또는 MCP를 통한 에이전트 연동
- [ ] 검증 정확도, 비용, 지연 시간 및 파이프라인 신뢰성 비교 평가

로드맵은 탐구 방향이며 확정된 출시 일정은 아닙니다. 각 기능은 작은 구현과 실험을 통해 필요성과 설계를 검증하며 확장합니다.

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
