# Atlas Worlds - Deployment Guide

## Overview

This guide covers deploying Atlas Worlds to production environments. We provide infrastructure-as-code for Kubernetes and Terraform configurations.

## Prerequisites

- **Kubernetes** 1.24+ (EKS, GKE, or on-premise)
- **kubectl** configured
- **Helm** 3.0+
- **Docker** images pushed to registry
- **DNS** domain configured
- **SSL/TLS** certificates (Let's Encrypt or custom)

## Pre-Deployment Checklist

- [ ] All services built and tested
- [ ] Database migrations tested
- [ ] Environment variables configured
- [ ] Secrets created in cluster
- [ ] Monitoring stack ready
- [ ] Backup strategy in place
- [ ] Scaling parameters defined
- [ ] Load testing completed

## Quick Start (Kubernetes)

### 1. Create Namespace

```bash
kubectl create namespace atlas
kubectl config set-context --current --namespace=atlas
```

### 2. Create Secrets

```bash
# Create database secret
kubectl create secret generic postgres-secret \
  --from-literal=password='your-secure-password' \
  -n atlas

# Create auth service secret
kubectl create secret generic auth-secret \
  --from-literal=database-url='postgresql://atlas:password@postgres:5432/atlas_prod' \
  --from-literal=redis-url='redis://redis:6379/0' \
  --from-literal=jwt-secret='your-jwt-secret' \
  -n atlas
```

### 3. Deploy Infrastructure

```bash
# PostgreSQL
kubectl apply -f infrastructure/kubernetes/base/postgres-pvc.yaml -n atlas
kubectl apply -f infrastructure/kubernetes/base/postgres-configmap.yaml -n atlas
kubectl apply -f infrastructure/kubernetes/base/postgres-deployment.yaml -n atlas

# Wait for PostgreSQL
kubectl wait --for=condition=ready pod -l app=postgres -n atlas --timeout=300s

# Run migrations
kubectl run -it --rm --restart=Never \
  --image=atlasworlds/auth:latest \
  --env="DATABASE_URL=postgresql://atlas:password@postgres:5432/atlas_prod" \
  -n atlas \
  -- alembic upgrade head
```

### 4. Deploy Services

```bash
# Auth service
kubectl apply -f infrastructure/kubernetes/base/auth-deployment.yaml -n atlas

# Gateway
kubectl apply -f infrastructure/kubernetes/base/gateway-deployment.yaml -n atlas

# Verify deployments
kubectl get deployments -n atlas
kubectl get pods -n atlas
```

### 5. Create Ingress

```bash
# Create TLS secret
kubectl create secret tls tls-secret \
  --cert=path/to/cert.crt \
  --key=path/to/key.key \
  -n atlas

# Apply ingress
kubectl apply -f - << EOF
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: atlas-ingress
  namespace: atlas
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - api.example.com
    secretName: tls-secret
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: gateway
            port:
              number: 80
EOF
```

### 6. Verify Deployment

```bash
# Get service endpoints
kubectl get svc -n atlas

# Check pod logs
kubectl logs deployment/gateway -n atlas -f

# Test health endpoints
kubectl port-forward svc/gateway 8000:80 -n atlas
curl http://localhost:8000/health
```

## Production Configuration

### Environment Variables

Set these for production:

```yaml
# Gateway
NODE_ENV: production
LOG_LEVEL: info
RATE_LIMIT_ENABLED: "true"
RATE_LIMIT_MAX_REQUESTS: "10000"

# Auth Service
ENVIRONMENT: production
DEBUG: "false"
LOG_LEVEL: INFO
JWT_ALGORITHM: RS256  # Use asymmetric crypto
```

### Resource Limits

```yaml
# Gateway
requests:
  cpu: 250m
  memory: 256Mi
limits:
  cpu: 500m
  memory: 512Mi

# Auth Service
requests:
  cpu: 250m
  memory: 256Mi
limits:
  cpu: 1000m
  memory: 1Gi
```

### Scaling

```bash
# Manual scaling
kubectl scale deployment gateway --replicas=5 -n atlas

# Autoscaling (already configured in manifests)
kubectl get hpa -n atlas
```

## Database Management

### Backups

```bash
# Create backup
kubectl exec -it pod/postgres-xxxxx -n atlas \
  -- pg_dump -U atlas atlas_prod > backup.sql

# Restore from backup
kubectl exec -i pod/postgres-xxxxx -n atlas \
  -- psql -U atlas atlas_prod < backup.sql
```

### Migrations

```bash
# Create migration job
kubectl run -it --rm --restart=Never \
  --image=atlasworlds/auth:latest \
  -n atlas \
  -- alembic upgrade head
```

## Monitoring & Logging

### Enable Prometheus Scraping

Already configured via annotations in deployments.

### View Logs

```bash
# All pods
kubectl logs -l app=gateway -n atlas -f

# Specific pod
kubectl logs pod/gateway-xxxxx -n atlas -f

# With timestamps
kubectl logs pod/gateway-xxxxx -n atlas --timestamps=true
```

### Performance Monitoring

```bash
# Pod resource usage
kubectl top pods -n atlas

# Node resource usage
kubectl top nodes

# Watch metrics
kubectl top pods -n atlas --watch
```

## Updating Services

### Blue-Green Deployment

```bash
# Deploy new version alongside old
kubectl set image deployment/gateway \
  gateway=atlasworlds/gateway:v1.2.0 \
  -n atlas \
  --record

# Monitor rollout
kubectl rollout status deployment/gateway -n atlas

# Rollback if needed
kubectl rollout undo deployment/gateway -n atlas
```

### Canary Deployments

Use Istio or Flagger for canary deployments (Phase 2+).

## Security Hardening

### Pod Security Policies

```bash
# Apply network policies
kubectl apply -f - << EOF
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: atlas-network-policy
  namespace: atlas
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: atlas
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: atlas
EOF
```

### Secrets Encryption

Enable encryption at rest:

```bash
# Update kube-apiserver with encryption config
--encryption-provider-config=/etc/kubernetes/encryption-config.yaml
```

### RBAC

```bash
# Create service account
kubectl create serviceaccount atlas-app -n atlas

# Create role
kubectl create role atlas-role \
  --verb=get,list,watch \
  --resource=pods \
  -n atlas

# Bind role
kubectl create rolebinding atlas-binding \
  --role=atlas-role \
  --serviceaccount=atlas:atlas-app \
  -n atlas
```

## Troubleshooting

### Pod Not Starting

```bash
# Check events
kubectl describe pod <pod-name> -n atlas

# Check logs
kubectl logs <pod-name> -n atlas

# SSH into pod
kubectl exec -it <pod-name> -n atlas -- /bin/sh
```

### Service Unreachable

```bash
# Check service
kubectl get svc -n atlas

# Check endpoints
kubectl get endpoints -n atlas

# Test connectivity
kubectl run -it --rm --image=curlimages/curl --restart=Never \
  -- curl http://gateway.atlas.svc.cluster.local
```

### Database Connection Issues

```bash
# Check PostgreSQL pod
kubectl get pods -l app=postgres -n atlas

# Check logs
kubectl logs -l app=postgres -n atlas

# Connect to PostgreSQL
kubectl exec -it pod/postgres-xxxxx -n atlas \
  -- psql -U atlas -d atlas_prod
```

## Disaster Recovery

### Backup Strategy

- Daily database backups
- Store in separate region
- Test restore procedures monthly

### Recovery Procedures

1. **Database Recovery**: Restore from latest backup
2. **Service Recovery**: Kubernetes automatically restarts failed services
3. **Data Recovery**: Use persistent volume backups

## Performance Tuning

### Database Connection Pooling

Already configured in services.

### Caching

Redis is configured for caching.

### CDN

Configure CloudFront/CloudFlare for static assets.

## Cleanup

```bash
# Delete namespace and all resources
kubectl delete namespace atlas

# Delete persistent volumes
kubectl delete pvc --all -n atlas

# Delete secrets
kubectl delete secrets --all -n atlas
```

## Further Reading

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [PostgreSQL Deployment Guide](https://www.postgresql.org/docs/)
- [Helm Charts](https://helm.sh/)
- [Production Checklist](./docs/deployment/production-checklist.md)

---

**Last Updated**: 2026-06-19
