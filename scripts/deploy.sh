#!/bin/sh
# Tells the Azure web app to run an image from Docker Hub. Needs `az login` first.
# Usage: deploy.sh IMAGE TAG RESOURCE_GROUP APP_NAME
set -eu
docker manifest inspect "$1:$2" > /dev/null || { echo "Image $1:$2 does not exist" >&2; exit 1; }
echo "Deploying $1:$2 to $4"
az webapp config container set --resource-group "$3" --name "$4" \
  --container-image-name "docker.io/$1:$2" --output none
