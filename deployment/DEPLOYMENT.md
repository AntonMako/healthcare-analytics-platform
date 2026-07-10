# Deployment Guide

## Local containers

Copy `.env.example` to `.env`, then run `docker compose up --build`. The dashboard
is exposed on port 8501, the OpenAPI service on 8000, and PostgreSQL on 5432.

## Production controls

- Store secrets in a managed secret store; never commit `.env`.
- Put API and dashboard behind TLS, SSO, role-based access, and an audited gateway.
- Use private networking for PostgreSQL, encrypted backups, rotation, and row-level security.
- Replace bind mounts with managed durable storage and a model registry.
- Run the pipeline as a separate scheduled job and promote versioned artefacts.
- Add OpenTelemetry, central logs, uptime checks, drift monitoring, and alert routing.
- Complete privacy impact, threat-model, clinical safety, bias, and regulatory reviews.
- Synthetic data are included for demonstration. Production data require lawful basis,
  minimisation, retention controls, de-identification, and jurisdiction-specific compliance.

## Kubernetes/cloud

Build the image once, deploy separate API and dashboard workloads, add readiness probes
against `/health`, and configure horizontal scaling. Use a managed PostgreSQL service.
Run database migrations as a gated release job before application rollout.

## Rollback

Retain immutable image and model versions. Roll back the application and model independently;
schema changes must be backward compatible or provide tested down migrations.

