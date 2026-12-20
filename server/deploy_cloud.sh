#!/bin/bash
# Deploys the whole project from the course's Cloud IDE.
# Usage: ./deploy_cloud.sh BACKEND_URL
# BACKEND_URL is the address the IDE opens when you launch port 3030.
set -euo pipefail
cd "$(dirname "$0")"

BACKEND_URL="${1:-}"
BACKEND_URL="${BACKEND_URL%/}"
REGISTRY="us.icr.io/${SN_ICR_NAMESPACE:?Run this in the Cloud IDE of the course}"

echo "== 1/4 Dealers and reviews service"
(cd database && docker build . -t nodeapp)
# Use whichever version of Docker Compose exists, or plain Docker if none does
if docker compose version > /dev/null 2>&1; then
    (cd database && docker compose up -d)
elif command -v docker-compose > /dev/null; then
    (cd database && docker-compose up -d)
else
    docker network inspect dealers > /dev/null 2>&1 ||
        docker network create dealers
    docker start db_container 2> /dev/null ||
        docker run -d --name db_container --network dealers \
            --network-alias mongo_db -v mongo_data:/data/db mongo:latest
    docker rm -f dealers_api > /dev/null 2>&1 || true
    docker run -d --name dealers_api --network dealers -p 3030:3030 nodeapp
fi
if [ -z "$BACKEND_URL" ]; then
    echo "Now launch port 3030 in the IDE, copy its address and run:"
    echo "./deploy_cloud.sh THE_ADDRESS"
    exit 0
fi
curl -sf --retry 5 --retry-delay 3 "$BACKEND_URL/fetchDealer/3" | grep -q full_name || {
    echo "No dealers found at $BACKEND_URL. Check the address."
    exit 1
}

echo "== 2/4 Sentiment analyzer on Code Engine"
ibmcloud ce project current > /dev/null || {
    echo "Code Engine is not ready. Create the project in the IDE, then run"
    echo "this script in the Code Engine CLI terminal."
    exit 1
}
docker build djangoapp/microservices -t "$REGISTRY/senti_analyzer"
docker push "$REGISTRY/senti_analyzer"
if ibmcloud ce application get --name sentianalyzer > /dev/null 2>&1; then
    ACTION=update
else
    ACTION=create
fi
ibmcloud ce application "$ACTION" --name sentianalyzer \
    --image "$REGISTRY/senti_analyzer" --registry-secret icr-secret --port 5000
SENTIMENT_URL=$(ibmcloud ce application get --name sentianalyzer --output url)
curl -sf --retry 5 --retry-delay 3 "$SENTIMENT_URL/analyze/Fantastic%20services"
echo

echo "== 3/4 Django on Kubernetes"
docker build . -t "$REGISTRY/dealership"
docker push "$REGISTRY/dealership"
sed -e "s|SN_ICR_NAMESPACE|$SN_ICR_NAMESPACE|" \
    -e "s|\"BACKEND_URL\"|\"$BACKEND_URL\"|" \
    -e "s|\"SENTIMENT_URL\"|\"$SENTIMENT_URL\"|" \
    deployment.yaml | kubectl apply -f -
kubectl rollout restart deployment/dealership
kubectl rollout status deployment/dealership --timeout=300s

echo "== 4/4 Admin user for the coursework (root / root)"
# An old pod can still be shutting down, so skip any that is "Terminating"
running_pod() {
    kubectl get pods -l run=dealership --no-headers |
        awk '$3 == "Running" { pod = $1 } END { print pod }'
}
if ! RESULT=$(kubectl exec "$(running_pod)" -- \
    env DJANGO_SUPERUSER_PASSWORD=root python manage.py createsuperuser \
    --noinput --username root --email root@example.com 2>&1); then
    if [[ "$RESULT" != *"already taken"* ]]; then
        echo "The admin user could not be created: $RESULT"
        kubectl get pods
        exit 1
    fi
fi
echo "$RESULT"

echo "Ready. Launch port 8000 in the IDE. Keep this terminal open."
echo "Press Ctrl+C to stop."
while true; do
    kubectl port-forward "$(running_pod)" 8000:8000 || true
    echo "Connection lost. Reconnecting..."
    sleep 3
done
