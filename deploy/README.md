# CivicLens deployment

## Local Docker Compose

Install Docker with Compose, then run at the repository root:

```bash
docker compose up --build -d --wait
python deploy/smoke.py http://127.0.0.1:8080/api
```

Dashboard: http://localhost:8080. API docs: http://localhost:8000/docs. Both ports are bound to loopback. Data and uploads persist in the named volume. To enable photo classification, copy your trusted EfficientNetV2 checkpoint to `models/final_model.pt` (not tracked by Git) before running Compose. Configure `OPENAI_API_KEY` in an uncommitted `.env` if you want vision-generated reports; the existing fallback handles omitted or failed AI calls. Never use an untrusted torch checkpoint. The demo without the model can still show statistics and manage manually submitted test complaints; the `/report` route returns 503 until model weights are present.

Use `docker compose down` to stop; avoid `down -v` unless intentionally deleting persistent data. Mobile can use the backend URL on a developer device with an appropriate local binding; the public API is not exposed by default.

## Kubernetes (local kind)

After building the Compose images, create a local cluster and load them:

```bash
kind create cluster --name civiclens
kind load docker-image --name civiclens civiclens-backend:local civiclens-dashboard:local
kubectl apply -k deploy/k8s
kubectl rollout status deployment/backend
kubectl rollout status deployment/dashboard
kubectl port-forward svc/dashboard 8080:8080
```

In another terminal: `python deploy/smoke.py http://127.0.0.1:8080/api`. The backend is intentionally single-replica with a persistent volume because SQLite and local uploads are not distributed storage. If using real inference, create `/data/models` inside the backend pod and copy a trusted checkpoint to `/data/models/final_model.pt`; restart the pod if replacing a loaded model. Create the optional `civiclens-ai` Kubernetes secret through your approved secret-management workflow with key `OPENAI_API_KEY` before using the AI integration. Both services are ClusterIP; do not create a public ingress for this unauthenticated prototype.

## Google Cloud (GKE + Artifact Registry)

The script works against an **existing** regional GKE cluster and existing Docker repository in Artifact Registry. It does not create billable resources or modify cloud IAM. With the required IAM access, authenticated `gcloud`, Docker, kubectl and GKE auth plugin, set `GCP_PROJECT`, `GCP_REGION`, `GKE_CLUSTER` and `GCP_REPOSITORY`. Run `deploy/gke-deploy.sh`. It builds CPU-based backend/dashboard images, tags them with the Git commit, pushes the images, applies resources to the `civiclens` namespace, and waits for rollout. GKE nodes must be allowed to pull the images; provide a default dynamic storage class. The deploy creates workloads and persistent storage that may incur fees. Use a dedicated development project and verify the authorized budget first.

Access the demo via `kubectl -n civiclens port-forward svc/dashboard 8080:8080`; run the same smoke check. No public endpoint is created. When done, scale down the deployments to stop workloads; delete the namespace **only** if you want to remove its persistent volume and data. To use in production, add authentication/authorization, photo privacy controls, rate limiting, database/object storage, TLS and monitoring.

## Verification

The GitHub Actions workflow builds the container images and tests the dashboard proxy, API health, complaints and statistics on Compose and on a kind Kubernetes cluster. Its green run is evidence of container and local cluster deployment, not a GKE deployment. An actual GKE rollout requires authorized cloud resources and must be verified separately. No live AI requests or model inference are tested by this workflow.
