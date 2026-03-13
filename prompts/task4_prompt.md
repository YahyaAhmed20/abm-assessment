# Task 4 – Kubernetes Deployment & Monitoring

## Objective
Set up a scalable and monitored environment for browser workers using Kubernetes. Ensure proper deployment, health checks, autoscaling, and alerting.

## Requirements
1. Deploy browser-worker pods in Kubernetes.
2. Use proper resource requests and limits for CPU/memory.
3. Implement:
   - Liveness probe
   - Readiness probe
4. Set up Horizontal Pod Autoscaler (HPA) based on CPU and memory utilization.
5. Configure Prometheus alerts for:
   - Worker down
   - High queue depth
   - High error rate
6. Store sensitive configuration in Kubernetes secrets (e.g., `RABBITMQ_URL`).

## Folder Structure

kubernetes/
├── alerts.yaml # Prometheus alert rules
├── browser-worker.yaml # Deployment
└── hpa.yaml # Horizontal Pod Autoscaler

## Execution
- Apply deployment and HPA:

```bash
kubectl apply -f browser-worker.yaml
kubectl apply -f hpa.yaml
kubectl apply -f alerts.yaml

Verify pods:

kubectl get pods -l app=browser-worker
kubectl describe hpa browser-worker-hpa

Expected Outcome

2-3 pods running initially, scaling automatically up to 20 based on resource usage.

Alerts triggered if any worker is down, queue depth is high, or error rate exceeds 10%.

All resources and secrets properly configured and monitored.

Notes

The HPA prevents rapid oscillation using stabilization windows.

Prometheus alert rules ensure early detection of issues.

All browser-worker pods connect securely to RabbitMQ using the secret URL.

