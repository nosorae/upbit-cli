# upbit-cli

Upbit 암호화폐 거래소 Open API CLI 래퍼.

## How to Run

```bash
# 개발 모드 설치
uv pip install -e ".[dev]"

# 또는 직접 실행
PYTHONPATH=src python3 -m upbit_cli <command> [options]
```

## Architecture

- `api/` — API 로직 (클라이언트, 인증, 파싱)
- `cli/` — Click 명령어
- `core/` — 유틸리티 (rate limiter)
- `output/` — text/json 렌더링

## Global Option

```
--format {text,json}   Output format (default: text)
```

## Environment Variables

```
UPBIT_ACCESS_KEY=<access key>    # Exchange API 사용 시 필수
UPBIT_SECRET_KEY=<secret key>    # Exchange API 사용 시 필수
```

## 공식 문서

- API Reference: https://docs.upbit.com/reference
