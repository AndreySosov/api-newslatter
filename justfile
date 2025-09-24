set windows-powershell := true

# run linter
lint:
    ruff check src --fix

# run mypy
mypy:
    mypy . --explicit-package-bases --exclude=example.py

# run all tests
test:
    docker compose -f tests/test.docker-compose.yml up -d --build
    docker logs  -f --since=0s tests

pre-commit:
    just lint
    just mypy
    just test