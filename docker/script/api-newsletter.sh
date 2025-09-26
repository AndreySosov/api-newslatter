#!/bin/bash

cd /app

cp docker/supervisor/api-newsletter.conf /etc/supervisor/conf.d/api-newsletter.conf

/usr/bin/supervisord

