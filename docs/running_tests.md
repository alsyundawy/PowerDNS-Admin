### Running tests

#### Unit Tests (Local Virtual Environment)

Run the standalone unit tests with `pytest` (Python max 3.10 recommended):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest -q tests/unit
```

#### Integration Tests (Docker Compose)

**NOTE:** Docker Compose integration tests will create `__pycache__` folders owned by `root`, which may cause tar header errors during rebuild unless removed as `root`.

1. Build test images

```bash
docker-compose -f docker-compose-test.yml build
```

1. Run integration tests

```bash
docker-compose -f docker-compose-test.yml up
```

1. Tear down the test environment

```bash
docker-compose -f docker-compose-test.yml down
docker-compose -f docker-compose-test.yml rm
```
