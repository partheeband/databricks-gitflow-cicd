# RUNBOOK.md — Databricks Gitflow CI/CD (`partheeband/databricks-gitflow-cicd`)

Operational guide for deploying, validating, rolling back, and auditing Databricks Asset Bundles (DABs) on Databricks Free Edition using GitHub Actions and Gitflow.

---

## 1. Environments & Isolation

| Environment | Branch / Trigger | Unity Catalog | GitHub Concurrency Group | `cancel-in-progress` |
| :--- | :--- | :--- | :--- | :--- |
| **DEV** | Push to `develop` / `workflow_dispatch` | `cicd_dev` | `databricks-dev-deployment` | `false` |
| **QA** | Push to `release/**` / `workflow_dispatch` | `cicd_qa` | `databricks-qa-deployment` | `false` |
| **PROD** | Push to `main` / `workflow_dispatch` | `cicd_prod` | `databricks-prod-deployment` | `false` |

* **Smoke test job:** `deployment_smoke_test` (`deployment-smoke-test-${bundle.target}`), configured with read-only catalog/schema checks (`SHOW CATALOGS`, `SHOW SCHEMAS IN`, `DESCRIBE SCHEMA`) and `validate_customer` assertions.
* **Shared workspace note:** All targets run against the Databricks Free Edition workspace, so verify catalog existence (`cicd_dev`, `cicd_qa`, `cicd_prod`) and job IDs before trusting a manual run.

---

## 2. Branching & Guardrails

* **Feature work:** `feature/*` → PR into `develop`.
* **Release promotion:** `develop` → cut `release/vX.Y.Z` → validate QA → PR into `main`.
* **Emergency fixes:** `main` → cut `hotfix/vX.Y.Z` → PR into `main` → tag release → back-merge into `develop`.
* **Main source guard:** `.github/workflows/main-branch-guard.yml` blocks PRs into `main` unless `github.head_ref` matches `release/*`, `hotfix/*`, or `revert-*`.
* **Branch protection:** Keep **Require a pull request before merging**, **Require branches to be up to date before merging**, and **Do not allow bypassing the above settings** enabled on `develop` and `main`.
* **Status checks:** `Python Unit Tests` is currently optional/advisory on protected branches; re-enable it as required before shipping real Delta/Lakeflow transformations.

---

## 3. Standard Deployments

1. Open a PR into the target integration/release branch and confirm required checks pass.
2. Merge using **Create a merge commit** so release history stays traceable.
3. Monitor the matching workflow in **Actions** (`Deploy Databricks DEV`, `Deploy Databricks QA`, or `Deploy Databricks PROD`).
4. Confirm all three steps complete in order:
   * `Validate Databricks Bundle`
   * `Deploy Databricks Bundle to <ENV>`
   * `Run <ENV> smoke test` (`databricks bundle run deployment_smoke_test -t <target>`)
5. **One-off QA check (no active `release/*` branch):** Use `workflow_dispatch` on **Deploy Databricks QA** only if you intentionally want a catch-up run; otherwise let QA wait for the next `release/*` branch.

---

## 4. Incident Response: Rollback & Hotfix

### Option A: Safe Revert PR (Preferred for `main`)
1. Use GitHub's **Revert** action on the offending PR/commit into `main` (allowed by the `revert-*` guard exception).
2. Confirm **Deploy Databricks PROD** finishes green and `deployment-smoke-test-prod` passes.
3. Sync the fix/revert into `develop` via PR so DEV does not re-introduce the fault on the next release.

### Option B: `hotfix/*` Patch
1. Branch `hotfix/vX.Y.Z` from `main` (not `develop`).
2. Apply the minimal fix and regression test; keep `src/` and `notebooks/` free of debug `RuntimeError` hooks.
3. Open PR `hotfix/vX.Y.Z` → `main`, merge, and publish GitHub Release tag `vX.Y.Z`.
4. Back-merge into `develop` (and any active `release/*` branch), then delete `hotfix/vX.Y.Z`.

---

## 5. Security, Dependencies & Drift Checks

* **Action pinning:** Keep `actions/checkout`, `databricks/setup-cli`, and other third-party actions pinned to 40-character commit SHAs with `permissions: contents: read` (and `id-token: write` only when OIDC is active).
* **Credentials:** Scope `DATABRICKS_HOST` and `DATABRICKS_TOKEN` per GitHub Environment (`dev`, `qa`, `prod`). Migrate to a service principal + GitHub OIDC (`DATABRICKS_AUTH_TYPE: github-oidc`) where account federation policies are supported; revoke retired PATs afterward.
* **Dependabot:** Maintain `.github/dependabot.yml` targeting `develop` for `github-actions` (and `pip` if applicable).
* **Drift check:** Run the scheduled read-only drift workflow (`databricks bundle validate -t prod`, `databricks bundle summary -t prod`, `databricks bundle run deployment_smoke_test -t prod`) with `concurrency.cancel-in-progress: true` to spot manual UI edits or broken bundle definitions.
