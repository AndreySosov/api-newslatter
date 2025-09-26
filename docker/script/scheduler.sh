#!/bin/bash

cd /app

cp docker/supervisor/scheduler.conf /etc/supervisor/conf.d/scheduler.conf

/usr/bin/supervisord

