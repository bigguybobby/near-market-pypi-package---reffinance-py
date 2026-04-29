# Validation

Minimal checks intended for this marketplace submission:

```bash
python3 -m compileall reffinance_py tests
PYTHONPATH=. python3 -m unittest discover -s tests
```

Network examples are optional and use public Ref Finance endpoints. No wallet keys or API secrets are required for tests.
