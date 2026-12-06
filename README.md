# OpenHire

A standalone, fictional recruitment platform built as a versioned software engineering demonstration. Use synthetic data only; no real employer or applicant data is included.

## Run locally

Python 3.11+ recommended.

```bash
python -m venv .venv
# activate .venv for your shell
python -m pip install -r requirements.txt
python -m uvicorn openhire.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Submit a fictional application. The local workbook is generated under `var/` and ignored by Git. Run one server worker for the Excel repository.

## Test

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Release

`v1.0.0` — recruitment landing page, validated form and local Excel storage.

This is a local demonstration, not an Internet-hardened HR system. No resume upload or real applicant data is supported. See [CHANGELOG](CHANGELOG.md).
