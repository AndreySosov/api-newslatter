set windows-powershell := true

# run linter
lint:
    ruff check

# run mypy
mypy:
    mypy . --exclude local_test --exclude tests  --exclude local_deploy --enable-incomplete-feature=InlineTypedDict

# run dev docker containers
docker:
    docker-compose -f ./local_deploy/docker-compose-dev.yml up -d --build

# run all tests
test +param="local":
    pytest --verbose --exitfirst --failed-first  --showlocals  --scope={{param}}


# run lint, mypy, tests
pre-commit:
    just lint
    just mypy
    just test