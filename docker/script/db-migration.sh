#!/bin/bash

alembic upgrade head

echo "Migration Done"

tail -f /dev/null
