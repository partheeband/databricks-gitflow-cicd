# Databricks CI/CD with Gitflow & Asset Bundles

A hands-on, enterprise-style CI/CD pipeline for **Databricks** using **Databricks Asset Bundles (DABs)**, **Unity Catalog**, and **GitHub Actions** following the **Gitflow** branching model.

This repository serves as both a working CI/CD reference and a practice playground built on Databricks Free Edition—demonstrating strict branch gating, per-environment catalog isolation, read-only smoke testing, concurrency control, safe rollbacks, and workflow hardening.

---

## Architecture & Environment Isolation

Each environment deploys from its own Gitflow branch into a dedicated Unity Catalog catalog with its own GitHub concurrency group:

| Environment | Trigger Branch / Event | Unity Catalog | Concurrency Group | `cancel-in-progress` |
| :--- | :--- | :--- | :--- | :--- |
| **DEV** | Push to `develop` / `workflow_dispatch` | `cicd_dev` | `databricks-dev-deployment` | `false` |
| **QA** | Push to `release/**` / `workflow_dispatch` | `cicd_qa` | `databricks-qa-deployment` | `false` |
| **PROD** | Push to `main` / `workflow_dispatch` | `cicd_prod` | `databricks-prod-deployment` | `false` |

---

## Repository Structure

```text
databricks-gitflow-cicd/
├── .github/
│   ├── dependabot.yml                 # Automated weekly PRs for GitHub Actions & pip (targets develop)
│   └── workflows/
│       ├── ci.yml                     # Lint (ruff) + unit tests (pytest)
│       ├── main-branch-guard.yml      # Blocks PRs into main unless release/*, hotfix/*, or revert-*
│       ├── deploy-dev.yml             # Validate, deploy, and smoke test DEV
│       ├── deploy-qa.yml              # Validate, deploy, and smoke test QA
│       ├── deploy-prod.yml            # Validate, deploy, and smoke test PROD
│       └── drift-check.yml            # Scheduled read-only PROD validate, summary & smoke check
├── notebooks/
│   └── deployment_smoke_test.py       # Read-only logic + Unity Catalog verification notebook
├── resources/
│   ├── customer_ingestion.job.yml     # Primary ingestion job definition
│   └── deployment_smoke_test.job.yml  # Lightweight serverless smoke-test job
├── src/
│   ├── __init__.py
│   └── bronze/
│       ├── __init__.py
│       └── ingest_customers.py        # Business validation helper (validate_customer)
├── tests/
│   └── test_ingest_customers.py       # Pytest unit tests
├── databricks.yml                     # Root Asset Bundle configuration & per-target variables
└── RUNBOOK.md                         # Operational guide for releases, hotfixes & rollbacks
```

---

## Gitflow Branching Rules

* **Feature work:** Branch `feature/*` from `develop` → open a PR into `develop`.
* **Release promotion:** Cut `release/vX.Y.Z` from `develop` (auto-deploys to QA) → open a PR into `main` to deploy to PROD.
* **Emergency hotfix:** Branch `hotfix/vX.Y.Z` from `main` → PR into `main` → tag release (e.g., `v1.0.1`) → back-merge into `develop`.
* **Rollback:** Use GitHub's **Revert** button on a faulty commit/PR on `main` (creates a `revert-*` branch permitted by the guard) and sync back into `develop`.

> **Branch Protection:** `main-branch-guard.yml` blocks direct `feature/*` or `develop` PRs into `main`. Only `release/*`, `hotfix/*`, and `revert-*` branches are allowed.

---

## Key Features & Safeguards

* **Per-Target Unity Catalog Isolation:** `databricks.yml` defines a `catalog` variable overridden per target (`cicd_dev`, `cicd_qa`, `cicd_prod`) so DEV never touches PROD data.
* **Read-Only Deployment Smoke Test:** `deployment_smoke_test` runs unit-level validation assertions (`validate_customer`) plus read-only SQL checks (`SHOW CATALOGS`, `SHOW SCHEMAS IN`, `DESCRIBE SCHEMA`) with zero mutating statements (`CREATE`/`DROP`/`ALTER`/`INSERT`).
* **Hardened GitHub Actions:**
  * Third-party actions pinned to immutable 40-character commit SHAs.
  * Minimal `permissions: contents: read`.
  * Separate **Validate**, **Deploy**, and **Run smoke test** steps for unmistakable failure logs.
  * Unique per-environment `concurrency:` groups with `cancel-in-progress: false`.
* **Security & Drift Hygiene:**
  * GitHub Advanced Security enabled for **Dependency graph**, **Dependabot alerts**, **malware alerts**, and **security updates**.
  * Templates prepared for `.github/dependabot.yml` (targeting `develop`) and weekly read-only `drift-check.yml`.

---

## Quick Start (Practice / Reproduce)

1. **Fork or clone** this repository and connect it as a Git folder in Databricks.
2. **Verify catalogs** in Databricks Catalog Explorer: `cicd_dev`, `cicd_qa`, and `cicd_prod` (each with a `default` schema).
3. **Configure GitHub Environments** (`dev`, `qa`, `prod`):
   * Restrict deployment branches (`dev` → `develop`, `qa` → `release/*`, `prod` → `main`).
   * Add `DATABRICKS_HOST` and `DATABRICKS_TOKEN` secrets to each environment.
4. **Run tests locally** (optional):
   ```bash
   pip install pytest ruff
   ruff check .
   pytest -v
   ```
5. **Validate the bundle** for DEV:
   ```bash
   databricks bundle validate -t dev
   ```
6. **Push a `feature/*` PR into `develop`** and watch **Deploy Databricks DEV** run Validate → Deploy → Smoke Test (`SMOKE_TEST_OK`).

---

## Operational Notes

* **Unit Tests (`ci.yml`):** Currently configured as advisory (not marked required on protected branches) for practice velocity. Re-enable **Python Unit Tests** as a required check before introducing production Delta/Lakeflow transformations.
* **Authentication Roadmap:** Migrate from environment-scoped `DATABRICKS_TOKEN` PATs to a Databricks **Service Principal + GitHub OIDC** (`DATABRICKS_AUTH_TYPE: github-oidc`) when your workspace tier supports account federation policies.
* **Runbook:** See [`RUNBOOK.md`](./RUNBOOK.md) for detailed incident response, rollback, and hotfix procedures.