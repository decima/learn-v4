# Connecteurs Node des TPs BDD (squelettes + dépendances figées par yarn.lock)
FROM node:22-bookworm-slim AS connectors
COPY connectors /opt/connectors
RUN for project in /opt/connectors/*/; do (cd "$project" && yarn install --frozen-lockfile --production) || exit 1; done

FROM golang:1.24-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    GOPATH=/go \
    PATH="/opt/jupyter/bin:/go/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv python3-pip ca-certificates git \
    && rm -rf /var/lib/apt/lists/*

# JupyterLab dans un venv isolé
RUN python3 -m venv /opt/jupyter \
    && /opt/jupyter/bin/pip install --no-cache-dir --upgrade pip jupyterlab

# Kernel GoNB + goimports + gopls (autocomplétion Go incluse via gopls)
RUN go install github.com/janpfeifer/gonb@latest \
    && go install golang.org/x/tools/cmd/goimports@v0.33.0 \
    && go install golang.org/x/tools/gopls@v0.18.1 \
    && gonb --install

# PHP 8.5 CLI (même version que la sandbox, via dépôt Sury Debian Bookworm)
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl gnupg \
    && curl -sSLo /usr/share/keyrings/deb.sury.org-php.gpg https://packages.sury.org/php/apt.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/deb.sury.org-php.gpg] https://packages.sury.org/php/ bookworm main" > /etc/apt/sources.list.d/php.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends php8.5-cli \
    && rm -rf /var/lib/apt/lists/*

# Kernel custom PHP 8.5 (exécution + autocomplétion Tab)
COPY php-kernel /opt/php-kernel
RUN chmod +x /opt/php-kernel/php_kernel.py \
    && mkdir -p /opt/jupyter/share/jupyter/kernels/php85 \
    && cp /opt/php-kernel/kernel.json /opt/jupyter/share/jupyter/kernels/php85/kernel.json

# Pilotes des kernels SQL et Cypher
RUN /opt/jupyter/bin/pip install --no-cache-dir "psycopg[binary]==3.3.9" "neo4j==6.4.1" "sqlparse>=0.5,<0.6"

# Kernels Node : chaque cellule devient un exercice du connecteur
COPY --from=connectors /usr/local/bin/node /usr/local/bin/node
COPY --from=connectors /opt/connectors /opt/connectors
COPY --from=datasets superheroes.json /opt/connectors/redis/exercices/
COPY --from=datasets solarsystem.csv steamdb-extrait.json /opt/connectors/mongodb/exercices/
COPY tp-kernels /opt/tp-kernels
RUN cp -r /opt/tp-kernels/specs/. /opt/jupyter/share/jupyter/kernels/

COPY templates /opt/templates
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /notebooks
EXPOSE 8888

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
