#!/bin/bash
# Starts the whole project on your computer. Stop Django with Ctrl+C.
set -e
cd "$(dirname "$0")"

# 1. MongoDB and the dealers and reviews service, on port 3030
(cd database && docker build -q . -t nodeapp && docker compose up -d)

# 2. The sentiment analyzer, on port 5050
docker build -q djangoapp/microservices -t senti_analyzer
docker start senti_analyzer 2>/dev/null ||
    docker run -d --name senti_analyzer -p 5050:5000 senti_analyzer

# 3. Django, on port 8000. These values take priority over djangoapp/.env
export backend_url=http://localhost:3030
export sentiment_analyzer_url=http://localhost:5050/
source djangoenv/bin/activate
python manage.py migrate
python manage.py runserver
