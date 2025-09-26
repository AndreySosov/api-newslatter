#!/bin/bash

cd /app

cp docker/supervisor/worker.conf /etc/supervisor/conf.d/worker.conf

/usr/bin/supervisord

