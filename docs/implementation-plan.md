# Phase-Wise Implementation Plan

This plan turns [problemStatement.md](./problemStatement.md) and [architecture.md](./architecture.md) into sequenced delivery phases. Each phase has clear outcomes, workstreams, dependencies, and exit criteria so the team can ship a farmer-usable MVP first, then harden for rural production use.

**North-star question (every phase):** Can a farmer on a basic Android phone get a **fast, understandable** answer—**genuine**, **suspicious**, or **cannot verify**—from a QR/barcode scan plus label photo?

---

## Overview

```mermaid
gantt
  title Implementation phases (indicative)
  dateFormat YYYY-MM-DD
  section Foundation
  Phase 0 Setup           :p0, 2026-01-01, 2w
  section MVP
  Phase 1 End-to-end MVP    :p1, after p0, 6w
  section Product
  Phase 2 Field readiness   :p2, after p1, 6w
  section Scale
  Phase 3 Scale and ML      :p3, after p2, 8w
  section Operate
  Phase 4 Production ops    :p4, after p3, 4w
```

Durations are **indicative** (2–6 person-months team depending on parallelism). Adjust to team size and pilot deadlines.

| Phase | Name | Primary goal | Farmer-visible outcome |
|-------|------|--------------|------------------------|
| **0** | Foundation | Repo, infra, contracts | — (internal) |
| **1** | MVP | Scan → registry + basic CV → verdict | Working verification on seeded data |
| **2** | Field readiness | Rural UX, auth, sync, offline queue | Usable in pilot villages |
| **3** | Scale & ML maturity | Real ingest, tuned models, stakeholders | Trustworthy at growing volume |
| **4** | Production operations | SLOs, security, observability | Stable regional deployment |

---

## Phase 0 — Foundation (≈ 1–2 weeks)

### Objectives

- Monorepo structure, local dev environment, shared API contracts.
- No user-facing features; unblock parallel frontend, backend, and ML work.

### Workstreams

| Workstream | Tasks | Owner hint |
|------------|-------|------------|
| **Repo & docs** | Create `frontend/`, `backend/`, `ml/`, `infra/`, `shared/` per architecture §15; README with dev prerequisites | Tech lead |
| **Infra** | Docker Compose: PostgreSQL, Redis, MinIO, API stub, mock CV; `.env.example` | Backend |
| **API contract** | OpenAPI skeleton: `POST /v1/verifications`, `GET /v1/verifications/{id}`, `GET /health`; shared Pydantic models exported to TS | Backend + frontend |
| **CI (minimal)** | Lint + unit test hooks on backend and frontend; build images | DevOps |
| **Data design** | Alembic/migrations v0: `manufacturer`, `product`, `batch`, `scan`, `verdict`, `scan_image`, `label_reference` | Backend |
| **ML spike** | Script: embedding similarity on 2–3 sample label pairs; document baseline scores | ML |

### Dependencies

- None (starting phase).

### Exit criteria

- [ ] `docker compose up` brings API + DB + Redis + MinIO + mock CV.  
- [ ] Frontend dev server calls `GET /health` through proxy.  
- [ ] Migrations apply cleanly on empty DB.  
- [ ] OpenAPI spec published under `shared/` and consumed by frontend codegen or hand-written client.

### Maps to problem statement

- Enables all four solution pillars without yet delivering the farmer journey.

---

## Phase 1 — End-to-end MVP (≈ 4–6 weeks)

### Objectives

Deliver **in-scope MVP** from problem statement §89–95 and architecture §14 (MVP column):

- Mobile scanning workflow and result display.  
- Registry lookup + image upload for CV.  
- Combined registry + **basic** label analysis and fusion rules.

### User journey (must work)

1. Open PWA → scan QR or barcode (manual entry fallback).  
2. Capture label photo (guided overlay).  
3. See processing → **verdict** + **reason codes** + short guidance.  
4. Optional: local scan history on device.

### Workstreams

#### 1.1 Frontend (React PWA)

| Task | Details |
|------|---------|
| App shell | Routes: home, scan, capture, result, history, education |
| Scanner | html5-qrcode or ZXing; HTTPS/local dev camera permissions |
| Upload pipeline | Client resize (~1280px, JPEG 0.8); multipart `POST /v1/verifications` |
| Result UI | Icon-first genuine / suspicious / cannot verify; map `reason_codes` to copy |
| i18n scaffold | English + one Indian language (e.g. Hindi) for verdicts and guidance |
| PWA manifest | Install prompt, basic offline shell (no queued verifications yet) |

#### 1.2 Backend (FastAPI)

| Task | Details |
|------|---------|
| Verification orchestrator | Parallel registry lookup + CV call; timeout → partial + `cannot verify` |
| Registry module | `PostgresRegistryAdapter`; parse canonical payload from scan string |
| Redis cache | Cache batch lookups by payload hash |
| Object storage | Store label images; link on `scan_image` |
| Decision engine v1 | Rules from architecture §5.3; configurable thresholds via env |
| Persistence | Full audit: `scan`, `verdict`, `signal_snapshot` |
| Rate limiting | Per-IP / device hash on verifications |
| Seed script | 3–5 products, batches, reference labels for demo |

#### 1.3 Manufacturer ingest (API only)

| Task | Details |
|------|---------|
| `POST /v1/ingest/batches` | API key auth; create/update batch + optional reference image URL |
| Validation | Required fields per architecture §8.2 batch schema |

#### 1.4 ML / CV service (MVP)

| Task | Details |
|------|---------|
| CV microservice | FastAPI + ONNX embedding model; quality gate (blur heuristic) |
| Reference bank | Load images by `product_id` from object storage or URLs on product |
| OCR v0 | Single engine (e.g. PaddleOCR or Tesseract); extract product name for consistency check |
| Response contract | `label_match_score`, `ocr_consistency`, `image_quality`, `model_version` |

#### 1.5 QA & pilot prep

| Task | Details |
|------|---------|
| Test matrix | Registered + good label → genuine; unknown code → suspicious; bad photo → cannot verify |
| Latency budget | Target p95 &lt; 8s on 3G throttled (stretch: &lt; 5s with async CV poll) |
| Demo dataset | 10+ authentic label photos; 3+ “ suspect ” scenarios (wrong layout, unknown code) |

### Dependencies

- Phase 0 complete (Compose, schema, OpenAPI).

### Exit criteria (aligned with success criteria)

| Criterion | Phase 1 target |
|-----------|----------------|
| **Accuracy** | Fusion rules behave correctly on seeded test matrix; no false **genuine** on known-bad scenarios in test set |
| **Speed** | End-to-end p95 within agreed budget on throttled network |
| **Usability** | ≤ 4 taps from open app to verdict (scan → photo → submit → result) |
| **Trust** | Every non-genuine outcome shows at least one human-readable reason |
| **Scalability** | CV service separable; ingest API loads batches without redeploy |

### Out of scope (explicitly defer)

- Regulator DB sync, OTP login, offline queue, manufacturer web portal, in-app enforcement cases, field chemical testing.

### Milestone demo

Stakeholder demo: farmer flow on Android Chrome against staging with seeded registry.

---

## Phase 2 — Field readiness (≈ 4–6 weeks)

### Objectives

Make the MVP usable for **pilot deployment** in rural conditions per problem statement: low bandwidth, variable literacy, extension workers and retailers as secondary users.

Architecture references: §13 (rural constraints), §14 Phase 2+ (accounts, offline, regulator sync).

### Workstreams

#### 2.1 Frontend

| Task | Details |
|------|---------|
| Offline queue | Queue scan payloads + images in IndexedDB; retry with backoff when online |
| Cached catalog | Optional lightweight product list for offline product picker (damaged code) |
| UX polish | Low-light capture hints; larger touch targets; education screens |
| Extension mode | Simple “verify for farmer” flow without extra complexity |
| History sync | When logged in, sync history from server |

#### 2.2 Backend

| Task | Details |
|------|---------|
| OTP auth | Phone OTP (farmer); optional retailer/extension role flag |
| User-linked scans | Associate scans with user when authenticated; still allow anonymous |
| Registry sync v1 | Scheduled job: import regulator/industry mirror (CSV/API adapter) |
| `CompositeRegistryAdapter` | Precedence: manufacturer ingest vs regulator mirror documented |
| Async CV default | `202` + poll for slow networks; registry partial in first response |
| Signed QR | Verify manufacturer signatures when present on payload |

#### 2.3 ML / CV

| Task | Details |
|------|---------|
| Improved quality gate | Glare detection; clearer `IMAGE_TOO_BLURRY` signal |
| Hindi/English OCR tuning | Basic preprocessing for field photos |

#### 2.4 Pilot operations

| Task | Details |
|------|---------|
| Pilot playbook | 2–3 villages; training script for extension workers |
| Feedback channel | Form or WhatsApp link for false positives/negatives |
| Metrics dashboard | Verdict counts, latency, registry hit rate (Grafana or managed) |

### Dependencies

- Phase 1 MVP stable on staging.  
- Pilot partner for registry sample or regulator export.

### Exit criteria

- [ ] 50+ real-world scans in pilot with &lt; 5% critical mis-verdicts (reviewed sample).  
- [ ] Offline queue successfully drains when connectivity returns.  
- [ ] OTP login and synced history work for pilot cohort.  
- [ ] Regulator or industry sync job runs on schedule with alerting on failure.  
- [ ] Hindi (or chosen locale) covers all farmer-facing strings.

### Maps to pain points

| Pain point | Phase 2 mitigation |
|------------|-------------------|
| No instant check | Offline queue + async CV keeps flow usable on poor networks |
| Opaque supply chain | Regulator mirror enriches registry beyond seed/manufacturer-only |

---

## Phase 3 — Scale & ML maturity (≈ 6–8 weeks)

### Objectives

**Scalability** goal from problem statement: ingest manufacturer data at volume, improve CV over time, support stakeholders without full enforcement scope.

Architecture references: §9.3–9.5, §14 Phase 2+ (portal, reporting, fine-tuned ML).

### Workstreams

#### 3.1 Manufacturer & data

| Task | Details |
|------|---------|
| Bulk ingest | Batch CSV/JSON upload; idempotent upsert; validation reports |
| Manufacturer portal v1 | Web UI: upload batches, manage reference labels, view scan stats |
| Reconciliation | Dashboard for mismatches between manufacturer and regulator sources |
| API keys & RBAC | Manufacturer admin vs operator roles |

#### 3.2 ML / CV

| Task | Details |
|------|---------|
| Label detector | Lightweight model for label region on bottle/pouch (reduce user crop error) |
| Fine-tuning | Train on pilot-collected authentic vs suspicious labels (with consent) |
| Model registry | Version pinning; gradual rollout; compare metrics A/B |
| Feedback loop | `ground_truth` field on scans; export for retraining |

#### 3.3 Product features

| Task | Details |
|------|---------|
| Suspicious product report | In-app report (photo + scan id); export to partner NGO/regulator — **not** full case management |
| Scan anomaly | Flag serial/batch scanned from many geographies in short window |
| Product fallback | Manual product select when code unreadable (CV-only path → conservative verdict) |

#### 3.4 Platform scale

| Task | Details |
|------|---------|
| Horizontal API scale | Multiple replicas behind load balancer |
| Read replica | PostgreSQL read path for registry lookups |
| CDN | Static PWA assets |

### Dependencies

- Phase 2 pilot data and manufacturer commitment for real batch feeds.  
- Labeled image dataset sufficient for fine-tuning (minimum hundreds per class).

### Exit criteria

- [ ] ≥ 1 manufacturer integrated via ingest API or portal with production-like volume.  
- [ ] CV model version ≥ 2 beats MVP embedding on held-out pilot set (defined metric, e.g. AUC or false-genuine rate).  
- [ ] p95 verification latency stable under 2× pilot peak load.  
- [ ] In-app suspicious reports delivered to agreed external workflow.

### Still out of scope

- Full regulatory case management.  
- Replacing government registration systems.  
- Field chemical composition analysis.

---

## Phase 4 — Production operations (≈ 3–4 weeks)

### Objectives

Regional **production** deployment with security, observability, and runbooks—without changing farmer-facing verdict taxonomy.

Architecture references: §11 Security, §12 Deployment, §12.3 Observability.

### Workstreams

| Area | Tasks |
|------|--------|
| **Security** | TLS/HSTS, secrets rotation, penetration test fixes, upload hardening |
| **SLOs** | Availability target (e.g. 99.5%); error budget; on-call rotation |
| **Observability** | Log aggregation, metrics, alerts (sync failure, CV SLA, ingest spike) |
| **DR & backup** | DB backups, restore drill, object storage lifecycle |
| **Compliance & privacy** | Data retention policy (images 90d); DPIA-style doc for farmer data |
| **Release process** | Staging → prod promotion; mobile PWA cache busting |

### Exit criteria

- [ ] Production environment live in target region.  
- [ ] Runbooks for registry sync failure, CV outage (degraded: registry-only with conservative fusion).  
- [ ] All architecture §11 controls implemented or explicitly waived with sign-off.

---

## Cross-phase workstream summary

| Workstream | Phase 0 | Phase 1 | Phase 2 | Phase 3 | Phase 4 |
|------------|---------|---------|---------|---------|---------|
| Frontend PWA | Stub | **Full MVP flow** | Offline, i18n, auth | Portal N/A (separate app optional) | Hardening |
| FastAPI core | Health | **Verifications + ingest** | Auth, sync, async | Bulk ingest, reports | SLO, security |
| Registry / DB | Schema | Seed + PG adapter | External sync | Reconciliation | Replica, backup |
| CV / ML | Spike | **MVP service** | OCR/quality | Fine-tune, detector | Model rollout |
| Infra | Compose | Staging | Pilot metrics | Scale out | Prod + DR |
| Docs | — | API + decision rules | Pilot playbook | Ingest guide, model card | Ops runbooks |

---

## Decision engine & docs (ongoing)

Create and maintain alongside Phase 1:

| Document | When |
|----------|------|
| `decision-engine-rules.md` | Start of Phase 1; update each threshold change |
| `api-spec.md` | Phase 0–1; auto-sync from OpenAPI |
| `manufacturer-ingest-guide.md` | Phase 1 ingest → expand Phase 3 |
| `ml-model-card.md` | Phase 1 CV MVP → mandatory update Phase 3 |

---

## Risk register (by phase)

| Risk | Phase | Mitigation |
|------|-------|------------|
| No real registry data | 1–2 | Seed data; pilot MOU with one manufacturer |
| CV false genuine | 1–3 | Conservative rules; cannot verify default; Phase 3 fine-tuning |
| Poor rural connectivity | 2 | Offline queue; async CV; compress images |
| Regulator data access delayed | 2–3 | Manufacturer-first registry; composite adapter |
| Low smartphone literacy | 2 | Icons, audio hints (optional), extension worker training |
| QR replay on fake packaging | 1–3 | CV label match + scan anomaly (Phase 3) |

---

## Team roles (suggested)

| Role | Phases active |
|------|----------------|
| Frontend engineer | 0–4 |
| Backend engineer | 0–4 |
| ML engineer | 0–3 (heavy 1, 3) |
| Product / UX | 1–2 (farmer & extension flows) |
| DevOps / SRE | 0, 2, 4 |
| Domain partner | 1–3 (manufacturer or ag extension NGO) |

---

## Definition of done (global)

A feature is **done** when:

1. It matches architecture boundaries and problem statement scope.  
2. It has automated tests or a documented manual test in the pilot matrix.  
3. Farmer-facing copy exists in all supported locales for that feature.  
4. Observability hooks exist (logs/metrics) for production-affecting paths.  
5. Security review for auth, ingest, and upload surfaces.

---

## Related documents

- [problemStatement.md](./problemStatement.md) — context, users, MVP scope, success criteria.  
- [architecture.md](./architecture.md) — components, flows, data model, phased capability table (§14).
