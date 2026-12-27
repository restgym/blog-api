#!/usr/bin/env bash
# Starts Blog API in RESTgym: see /infrastructure/api/restgym-api.sh

source /infrastructure/api/restgym-api.sh
source /infrastructure/api/restgym-mysql.sh

RESTGYM_PROXY_SCRIPTS=(/api/scripts/auth.py)

# MySQL, with the database created when the image is built (database/init.sh)
restgym_start_mysql

# jwtExpirationInMs: the access tokens last 24 days (the maximum) instead of 1 hour, so that of the proxy cannot expire
restgym_run_api 8080 \
    java -javaagent:/infrastructure/jacoco/org.jacoco.agent-0.8.12-runtime.jar=includes=*,output=tcpserver,port=12345,address=127.0.0.1 \
        -Dfile.encoding=UTF-8 \
        -Dapp.jwtExpirationInMs=2147483647 \
        "-Dspring.datasource.url=jdbc:mysql://localhost:3306/blogapi?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true" \
        -Dspring.datasource.username=blog \
        -Dspring.datasource.password=blog \
        -jar /api/blog-api.jar
