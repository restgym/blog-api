# Blog API
# Base image: Ubuntu 22.04, Java 11 (headless JRE), mitmproxy and the RESTgym infrastructure (see infrastructure/api/Dockerfile)
FROM restgym/api-base:java11

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        mysql-server \
    && rm -rf /var/lib/apt/lists/*

# The API: its executable, its specifications and scripts
COPY ./apis/blog/ /api/

# The classes of the API, extracted from its executable to compute the code coverage
RUN python3 /infrastructure/api/extract-classes.py com.sopromadze.blogapi

# MySQL database, created when the image is built (see database/init.sh and infrastructure/api/restgym-mysql.sh)
RUN bash /api/database/init.sh

# Startup script (in /api): starts the API, the collection of code coverage and the proxy (see infrastructure/api/restgym-api.sh)
ENTRYPOINT ["bash", "/api/entrypoint.sh"]
