# final-prjt

실시간 날씨 데이터 분석 파이프라인 (데이터 & I/O 중심) 구현 저장소입니다.

## 구현 범위

- 외부 API 연동: JSON 수집, 예외 처리, Retry(지수 백오프 + 지터)
- 데이터 정제: 스키마 검증, 필수 필드 누락/타입 오류 처리, 결측치 관리
- 데이터 분석: 기간 내 최고/최저 기온 계산, IQR 기반 이상치 플래그
- 성능 최적화: 단일 패스 집계 O(n), 해시 기반 중복 제거 O(n), 불필요한 O(n^2) 루프 제거
- 결과 저장: CSV/JSON 출력

## 프로젝트 구조

```
src/weather_pipeline/
	api_client.py      # 외부 API 호출 및 재시도
	config.py          # 실행/재시도 설정
	models.py          # 레코드 모델 및 검증
	processing.py      # 기간 분석 및 이상치 플래그
	io_utils.py        # CSV/JSON 저장
	pipeline.py        # 수집-정제-분석-저장 오케스트레이션
	cli.py             # 실행 엔트리포인트
app/
	main.py            # FastAPI 서버 엔트리포인트(Swagger UI)
tests/
	test_models.py
	test_processing.py
benchmarks/
	benchmark_processing.py
```

## 빠른 시작

1. 의존성 설치

```bash
pip install -r requirements.txt
```

2. 1회 실행 예시

```bash
PYTHONPATH=src python -m weather_pipeline.cli \
	--api-url "https://example.com/weather" \
	--station-id "seoul-001" \
	--poll-seconds 60 \
	--period-hours 24 \
	--max-cycles 1 \
	--output-json output/weather_records.json \
	--output-csv output/weather_records.csv
```

3. 테스트

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

4. 벤치마크

```bash
PYTHONPATH=src python benchmarks/benchmark_processing.py
```

## Swagger UI 접속 정보

이 저장소에는 Swagger UI를 위한 FastAPI 서버 엔트리 파일이 포함되어 있습니다.

1. Swagger UI 관련 의존성 설치

```bash
pip install -r requirements.txt
```

2. API 서버 실행 예시

```bash
/workspaces/final-prjt/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

3. Swagger UI 접속 주소

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

참고

- dev container/원격 환경에서는 로컬 포트 포워딩 후 같은 주소로 접속하면 됩니다.
- 기본 헬스 체크: http://localhost:8000/health

## API 응답 형식

다음 중 하나를 지원합니다.

- 단일 객체
- 객체 배열
- data 키 내부 배열: {"data": [...]} 

필수 필드

- timestamp (ISO8601)
- station_id (문자열)
- temperature (숫자)

선택 필드

- humidity, pressure, wind_speed, conditions

## 출력

- 레코드 JSON: output/weather_records.json
- 레코드 CSV: output/weather_records.csv
- 요약 JSON: output/weather_records.summary.json

요약에는 count, min/max, outlier_count, fetched/valid/invalid 통계가 포함됩니다.
