#!/bin/bash

cd /app

cp docker/supervisor/newsletter.conf /etc/supervisor/conf.d/newsletter.conf

/usr/bin/supervisord

