# DevOps in this project

| Concept | Plain meaning | Here | Interview answer |
|---|---|---|---|
| Version control | History of every change | Git | "Every change is traceable and reversible." |
| Branching | Work on a copy | `feature/*` into `main` | "main is always deployable." |
| Pull request | Check before accepting | PR template | "It records what changed and why." |
| Continuous integration | Test every change | `ci.yml` | "Lint, unit tests and dbt build run on every PR." |
| Continuous deployment | Publish automatically | `deploy.yml` | "A merge to main rebuilds and publishes the dashboard." |
| Quality gate | Failure blocks the change | Protected `main` | "Code that fails checks cannot be merged." |
| Scheduling | Jobs run unattended | Daily cron | "Data refreshes every morning." |
| Idempotency | Re-running is safe | Full reload | "A retry never creates duplicates." |
| Reproducibility | Same result anywhere | Pinned versions | "Laptop and CI use the same packages." |
| Versioning | Label each release | `VERSION`, tags, changelog | "I use semantic versioning." |
| Least privilege | Minimum permissions | `permissions:` blocks | "Each workflow gets only what it needs." |
| Secrets | Keys stay out of code | `.env.example`; no key needed yet | "Keys would live in GitHub Secrets." |
