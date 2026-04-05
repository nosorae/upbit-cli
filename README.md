# upbit-cli

Machine-readable CLI wrapper for the Upbit quotation and exchange APIs.

## Runtime

- Python `3.11+`
- Configure secrets in `.env` or environment variables:
  - `UPBIT_ACCESS_KEY`
  - `UPBIT_SECRET_KEY`
  - optional: `UPBIT_BASE_URL`, `UPBIT_TIMEOUT_SECONDS`

## Command surface

- `upbit price KRW-BTC --format json`
- `upbit bars KRW-BTC --unit 1 --count 60 --format json`
- `upbit orderbook KRW-BTC --count 15 --format json`
- `upbit trades KRW-BTC --count 50 --format json`
- `upbit balance --format json`
- `upbit order-chance KRW-BTC --format json`
- `upbit buy KRW-BTC --price 100000 --volume 0.001 --type limit --confirm --format json`
- `upbit sell KRW-BTC --price 110000 --volume 0.001 --type limit --confirm --format json`
- `upbit order <UUID> --format json`
- `upbit orders --state open --format json`
- `upbit cancel <UUID> --format json`

`--format json` works both as a global option (`upbit --format json bars ...`) and as a command option (`upbit bars ... --format json`).
