#!/usr/bin/env bash
# Deploy into an EXISTING GKE cluster; no cluster creation or public load balancer.
set -euo pipefail
: "${GCP_PROJECT:?Set your GCP project ID}"
: "${GCP_REGION:?Set the Artifact Registry and GKE region}"
: "${GKE_CLUSTER:?Set the existing GKE cluster name}"
: "${GCP_REPOSITORY:?Set the existing Artifact Registry Docker repository}"
cd "$(dirname "$0")/.."
image_root="${GCP_REGION}-docker.pkg.dev/${GCP_PROJECT}/${GCP_REPOSITORY}"
tag="$(git rev-parse --short=12 HEAD)"
gcloud auth configure-docker "${GCP_REGION}-docker.pkg.dev" --quiet
for service in backend dashboard; do
  context=backend
  [[ "$service" == dashboard ]] && context=civiclens-dashboard
  docker build -t "$image_root/civiclens-$service:$tag" "$context"
  docker push "$image_root/civiclens-$service:$tag"
done
gcloud container clusters get-credentials "$GKE_CLUSTER" --region "$GCP_REGION" --project "$GCP_PROJECT"
namespace=civiclens
kubectl create namespace "$namespace" --dry-run=client -o yaml | kubectl apply -f -
staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT
cp deploy/k8s/* "$staging/"
for service in backend dashboard; do
  sed -i "s|image: civiclens-$service:local|image: $image_root/civiclens-$service:$tag|" "$staging/resources.yaml"
done
kubectl -n "$namespace" apply -k "$staging"
kubectl -n "$namespace" rollout status deployment/backend --timeout=300s
kubectl -n "$namespace" rollout status deployment/dashboard --timeout=300s
echo 'Private dashboard: kubectl -n civiclens port-forward svc/dashboard 8080:8080'
