# RateLimit ⏱️
![CI](https://github.com/realMNohgee/ratelimit/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Multi-constraint rate limiter & scheduler.** Schedule agent tool calls to stay within API rate limits, token budgets, and dollar caps — all simultaneously.

> Part of the **Agentic Reliability Suite**.

## Install
```bash
git clone git@github.com:realMNohgee/ratelimit.git
cd ratelimit
python3 ratelimit.py --help
```

## Quick start
```bash
python3 ratelimit.py scaffold > limits.json
python3 ratelimit.py check --limits limits.json --history '[]'
python3 ratelimit.py schedule --limits limits.json --planned 20
```

## License
MIT — see [LICENSE](LICENSE).

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
