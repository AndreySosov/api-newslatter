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
test:
    pytest --verbose --exitfirst --failed-first  --showlocals


# run lint, mypy, tests
pre-commit:
    just lint
    just mypy
    just test

# run commitezen commit
c:
    cz commit

# run commitezen bump version
new-ver:
    cz bump
    uv sync
    git add uv.lock
    git commit --amend --no-edit
    git tag -f v$(cz version --project)
