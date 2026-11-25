# System Architecture — Counterfeit Pesticide Detection Platform

This document describes the technical architecture for the platform defined in [problemStatement.md](./problemStatement.md). It covers system context, major components, data flows, integration points, and deployment considerations for an MVP that scales toward production.

**Stack alignment (from problem statement):** React (client), FastAPI (APIs), ML/computer vision (label analysis), QR/barcode scanning, and an **authoritative product registry** for batch and product cross-verification.

---

## 0. Traceability to problem statement

### 0.1 Solution pillars → architecture components

| Problem statement pillar | Architectural realization |
|--------------------------|---------------------------|
| Identifier capture (QR / barcode) | React PWA scan feature, camera + decoder libraries, canonical payload parser |
| Registry cross-verification | FastAPI registry module, PostgreSQL + Redis cache, adapters to manufacturer ingest and regulator mirrors |
| Label consistency analysis | CV inference service (layout, logos, OCR, similarity vs. reference bank) |
| Unified risk signal | Decision engine fusing registry + CV (+ optional manual hints later); farmer-facing guidance |

### 0.2 Pain points → design responses

| Pain point | Design response |
|------------|-----------------|
| Opaque supply chain | Batch records linked to `manufacturer_id`, `product_id`, regulatory IDs; ingest API for serialization data |
| Visual deception | Reference label bank + embedding/OCR consistency checks |
| No instant check | Single `/verifications` flow; parallel registry + CV; p95 latency target for rural networks |
| High cost of failure | Verdict policy biased against false **genuine**; clear **suspicious** with actionable reason codes |

### 0.3 Success criteria → non-functional targets

| Criterion | Target in architecture |
|-----------|------------------------|
| Accuracy | Explicit fusion rules; **cannot verify** when image or data is insufficient |
| Speed | Parallel paths; async CV with poll; registry partial results returned first when useful |
| Usability | Minimal scan → photo → verdict screens; i18n; icon-first outcomes |
| Trust | Transparent `reason_codes` (e.g. code not in registry, label mismatch) |
| Scalability | Separate CV service; manufacturer ingest; model versioning and feedback loop |

### 0.4 In scope / out of scope (MVP boundary)

**In scope:** mobile scanning workflow, registry lookup API, image upload for CV, combined registry + basic label rules.

**Out of scope (initial):** regulatory case management, replacing government registration systems (integrate/mirror only), field chemical composition testing, laboratory-grade analysis.

---

## 1. Architecture goals and constraints

| Goal | Architectural implication |
|------|---------------------------|
| Field-usable on basic smartphones (Android) | Mobile-first React PWA; compressed images; progressive loading |
| Results in seconds on rural networks | Parallel registry + CV; timeouts with partial results |
| Simple outcomes | Three verdicts only: **genuine**, **suspicious**, **cannot verify** — no raw score dumps in UI |
| Conservative when uncertain | Decision engine favors **cannot verify** over false **genuine** |
| Trust and auditability | Append-only scan/verdict audit log; reproducible `signal_snapshot` per decision |
| Low bandwidth, variable literacy | Large touch UI, localized strings, optional manual code entry fallback |
| Manufacturer / regulator data | Batch ingestion APIs; read-only sync from registered product sources |
| Future offline tolerance | Client-side scan queue, cached product metadata (**phase 2**, per problem statement) |

**Quality attributes:** availability (regional deployment), security (minimal farmer PII), maintainability (modular services), observability (structured logs, scan metrics).

---

## 2. System context (C4 — Level 1)

External actors and the platform boundary (aligned with problem statement vision diagram):

```mermaid
flowchart TB
  Farmer[Farmer / extension worker]
  Retailer[Retailer optional]
  Mfg[Manufacturer / distributor]
  Reg[Regulator registered product DB]

  subgraph Platform[Counterfeit Pesticide Detection Platform]
    App[React mobile web app]
    API[FastAPI backend]
    ML[CV / ML label analysis]
  end

  Farmer --> App
  Retailer --> App
  App -->|Scan QR / barcode| API
  API --> ML
  API --> Registry[Product registry]
  Mfg -->|batch and product registration| API
  Reg -->|registered product sync| API
  Registry --- API
```

**Primary interactions:**

- Farmers scan **QR or barcode** and capture label photos; receive **genuine**, **suspicious**, or **cannot verify** with short guidance (e.g. contact dealer, do not apply, scan again).
- Manufacturers upload serialized batch records (product SKU, batch ID, QR payload, validity window).
- The platform maintains an **operational registry** (database + cache) synchronized from manufacturer ingest and optional regulator/industry mirrors — the authoritative source for verification at scan time.

This platform is a **practical first line of defense** at the supply-chain edge; it does not replace formal enforcement or lab analysis.

---

## 3. Container view (C4 — Level 2)

Logical deployable units for MVP:

```mermaid
flowchart TB
  subgraph Client[Client tier]
    PWA[React PWA]
    Cam[Camera / QR and barcode scanner]
    PWA --- Cam
  end

  subgraph Edge[Edge optional]
    CDN[Static assets CDN]
  end

  subgraph AppTier[Application tier]
    GW[API Gateway / reverse proxy]
    API[FastAPI core API]
    Auth[Auth service module]
    Verif[Verification orchestrator]
    Ingest[Manufacturer ingest module]
    RegSync[Registry sync module]
  end

  subgraph DataTier[Data tier]
    PG[(PostgreSQL product registry)]
    Redis[(Redis cache)]
    OBJ[(Object storage S3-compatible)]
  end

  subgraph Intelligence[ML tier]
    CVSvc[CV inference service]
    OCR[OCR / text match worker]
  end

  subgraph External[External]
    Govt[Govt / industry product DB mirror]
  end

  PWA --> CDN
  PWA --> GW
  GW --> API
  API --> Auth
  API --> Verif
  API --> Ingest
  API --> RegSync
  Verif --> PG
  Verif --> Redis
  Verif --> OBJ
  Verif --> CVSvc
  CVSvc --> OCR
  Ingest --> PG
  RegSync --> PG
  RegSync --> Govt
```

| Container | Responsibility |
|-----------|----------------|
| **React PWA** | Scan, history, education; i18n; verdict and guidance display |
| **FastAPI core** | REST API, validation, rate limits, orchestration entrypoint |
| **Verification orchestrator** | Parallel registry lookup + CV job; fuse scores; persist audit trail |
| **Registry sync module** | Pull/push updates from regulator mirrors; reconcile with manufacturer ingest |
| **CV inference service** | Label region handling, embedding similarity, OCR-assisted checks, anomaly flags |
| **PostgreSQL** | Products, batches, scans, verdicts, manufacturer uploads, audit log |
| **Redis** | Hot registry lookups, idempotency keys, CV job status |
| **Object storage** | Label images (retention policy); reference label templates |

---

## 4. Core verification flow

End-to-end sequence for a single scan session:

```mermaid
sequenceDiagram
  participant U as Farmer app
  participant API as FastAPI
  participant R as Registry cache
  participant PG as Product registry DB
  participant CV as CV service
  participant S as Object storage
  participant D as Decision engine

  U->>API: POST /v1/verifications (code, label images)
  API->>API: Validate payload; rate limit; auth optional in MVP
  par Registry path
    API->>R: Lookup product/batch by scanned payload
    alt cache miss
      R->>PG: Resolve batch and product record
      PG-->>R: Registry metadata
      R-->>API: Registry result
    else cache hit
      R-->>API: Registry result
    end
  and CV path
    API->>S: Store image(s)
    API->>CV: Analyze label (product hint from code if known)
    CV-->>API: layout score, OCR fields, anomaly score
  end
  API->>D: Fuse registry + CV signals
  D-->>API: verdict + reason_codes + confidence
  API->>API: Persist scan audit row with signal_snapshot
  API-->>U: Verdict + localized guidance
```

**Identifier parsing:** QR and barcode payloads normalize to a canonical key (`manufacturer_id`, `product_id`, `batch_id`, `serial` where present) before registry lookup.

**Optional manual input (later):** Product picker when code is damaged — feeds CV reference selection only; does not bypass registry checks.

---

## 5. Decision engine (authenticity fusion)

Registry and CV are merged in a dedicated **decision module** (library inside FastAPI) so farmers see one unified risk signal, per problem statement.

### 5.1 Inputs

| Signal | Source | Example output |
|--------|--------|----------------|
| `registry_status` | Product registry | `registered`, `unknown`, `revoked`, `expired` |
| `code_integrity` | Signed QR payload when manufacturer provides it | `valid_signature`, `invalid`, `unsigned` |
| `label_match_score` | CV embedding vs. reference | 0.0–1.0 |
| `ocr_consistency` | OCR vs. registry product name | match / mismatch / unreadable |
| `image_quality` | Blur/glare detection | pass / fail |

### 5.2 Verdict taxonomy

Matches problem statement user outcomes:

- **Genuine** — Registry confirms active batch **and** label/CV signals meet thresholds (or strong registry match with acceptable image).
- **Suspicious** — Registry miss, signature failure, label mismatch, revoked/expired batch, or high CV anomaly.
- **Cannot verify** — Poor image, no reference template, upstream timeout, or conflicting signals below confidence policy.

### 5.3 Example rule policy (MVP)

```text
IF registry_status == revoked OR code_integrity == invalid
  THEN suspicious (reason: revoked or tampered code)

ELSE IF registry_status == registered AND label_match_score >= T_high AND ocr_consistency != mismatch
  THEN genuine

ELSE IF registry_status == unknown AND label_match_score >= T_high
  THEN suspicious (reason: code not in registry)

ELSE IF registry_status == registered AND label_match_score < T_low
  THEN suspicious (reason: label inconsistency)

ELSE
  THEN cannot_verify (aggregate reasons)
```

Thresholds `T_high`, `T_low` are configurable per product line. **False genuine is costlier than false suspicious.**

### 5.4 Reason codes (farmer-facing)

Structured codes mapped to localized strings — supports **trust** goal from problem statement:

- `REGISTRY_NOT_FOUND` — “code not in registry”
- `BATCH_EXPIRED`, `BATCH_REVOKED`
- `LABEL_LAYOUT_MISMATCH`, `OCR_PRODUCT_NAME_MISMATCH`
- `IMAGE_TOO_BLURRY`, `SERVICE_TIMEOUT`

Guidance templates: contact dealer, do not apply until verified, scan again with better lighting.

---

## 6. Frontend architecture (React)

### 6.1 Structure

```text
frontend/
  src/
    app/                 # routes, layout, i18n provider
    features/
      scan/              # QR / barcode, camera capture
      verification/      # result screen, reasons, guidance, retry
      history/           # past scans (local + synced when auth exists)
      education/         # static help content
    shared/
      api/               # typed client, retry, compression
      ui/                # accessible components, large touch targets
    workers/             # image resize before upload
```

### 6.2 Key technical choices

- **PWA** — Responsive mobile web for Android-heavy rural users; installable without app store dependency.
- **Scanner** — Browser camera + decoder (e.g. ZXing / html5-qrcode); manual code entry fallback.
- **Images** — Client-side resize (max edge ~1280px, JPEG ~0.8) for low bandwidth.
- **i18n** — react-i18next; server `reason_codes` + client copy for Hindi/English and expansion.
- **State** — React Query for verification and polling when CV is async.
- **UX** — Icon-first genuine / suspicious / cannot verify; minimal steps from scan to answer.

### 6.3 Screens (MVP)

1. Home → Scan QR or barcode  
2. Capture label photo (guided overlay for label region)  
3. Processing (show registry progress first when available)  
4. Verdict + guidance (scan again, dealer contact — reporting via external link in MVP if needed)  
5. History (device-local until accounts in phase 2)

---

## 7. Backend architecture (FastAPI)

### 7.1 Module layout

```text
backend/
  app/
    main.py
    api/v1/
      verifications.py
      products.py          # read-only product catalog
      ingest.py            # manufacturer API (API key)
      health.py
    core/
      config.py
      security.py
      rate_limit.py
    domain/
      models/              # Pydantic + SQLAlchemy models
      decision/            # fusion rules engine
      registry/            # cache + external registry adapters
    services/
      verification_service.py
      cv_client.py
      storage_service.py
      registry_sync_service.py
    workers/               # optional Celery/RQ for async CV and sync jobs
```

### 7.2 API surface (MVP)

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/v1/verifications` | Submit scan + images; sync or async response |
| `GET` | `/v1/verifications/{id}` | Poll async job status |
| `GET` | `/v1/products/{id}` | Product metadata for UI |
| `POST` | `/v1/ingest/batches` | Manufacturer batch registration (secured) |
| `GET` | `/health` | Liveness |

**Async mode:** If CV exceeds ~2s, return `202` with `verification_id`; client polls. Registry slice may appear in partial response immediately.

### 7.3 Authentication (phased)

| Phase | Model |
|-------|--------|
| MVP | Anonymous scans with device hash + rate limit; ingest uses API keys |
| Phase 2 | OTP login for farmers; extension worker / retailer roles |
| Phase 3 | Manufacturer SSO / mTLS for bulk ingest |

---

## 8. Product registry integration

The problem statement specifies an **authoritative registry of legitimate batches and products** — not a particular ledger technology. Architecture treats the registry as a **trust domain** backed by curated data sources and audit logs.

### 8.1 Conceptual model

```mermaid
flowchart LR
  Mfg[Manufacturer ingest] --> PG[(PostgreSQL registry)]
  Reg[Govt / industry mirror] --> Sync[Registry sync]
  Sync --> PG
  PG --> Cache[Redis]
  Verif[Verification orchestrator] --> Cache
  Verif --> PG
  Verif --> Audit[(Append-only audit log)]
```

1. **Operational registry (PostgreSQL + Redis)** — Authoritative for low-latency verification at scan time.  
2. **Sources of truth upstream** — Manufacturer serialization feeds and regulator registered-product databases (integrated or mirrored, not replaced).  
3. **Audit log** — Immutable append-only record of scans and verdicts for accountability and model feedback.

### 8.2 Batch record (logical schema)

```json
{
  "batch_id": "uuid",
  "manufacturer_id": "string",
  "product_id": "string",
  "registration_number": "regulatory ref",
  "mfg_date": "date",
  "expiry_date": "date",
  "status": "active|revoked|expired",
  "qr_payload_hash": "sha256",
  "source": "manufacturer_ingest|regulator_sync",
  "metadata_uri": "optional https reference image"
}
```

### 8.3 Adapter pattern

`RegistryPort` interface:

- `PostgresRegistryAdapter` — MVP default queries.  
- `ExternalRegistryAdapter` — HTTP/CSV/bulk API from government or industry DB.  
- `CompositeRegistryAdapter` — Merge manufacturer and regulator views with precedence rules.

FastAPI remains agnostic to how upstream registration systems are operated; this project **integrates or mirrors** them per scope boundaries.

---

## 9. ML / computer vision pipeline

Implements **label consistency analysis** from the problem statement: layout, logos, text regions, color patterns vs. references or trained models.

### 9.1 Pipeline stages

```mermaid
flowchart LR
  IMG[Label image] --> Q[Quality gate]
  Q -->|fail| NV[cannot verify path]
  Q -->|pass| DET[Label region detect]
  DET --> NORM[Normalize crop]
  NORM --> EMB[Embedding model]
  EMB --> SIM[Similarity vs reference bank]
  NORM --> OCR[OCR pipeline]
  OCR --> TXT[Text field validation]
  SIM --> SCORE[label_match_score]
  TXT --> SCORE
  SCORE --> OUT[CV result DTO]
```

### 9.2 Reference label bank

Per `product_id`:

- Official reference images from manufacturer ingest.  
- Versioned templates when packaging changes.  
- CV selects references using registry hit from scanned code or fallback product selection.

### 9.3 Models (MVP → mature)

| Stage | MVP | Mature |
|-------|-----|--------|
| Detection | User-guided crop overlay | Lightweight detector for label on bottle/pouch |
| Similarity | Pretrained embedding + cosine similarity | Fine-tuned on authentic vs. suspect packaging |
| OCR | Tesseract / PaddleOCR | Domain-tuned Hindi/English labels |
| Anomaly | Similarity threshold | Dedicated counterfeit classifier |

### 9.4 CV service deployment

- Python microservice (FastAPI + ONNX/PyTorch) on internal network for MVP.  
- Shared Pydantic contracts between API and CV service.  
- `model_version` returned in CV responses for audit and scalability of retraining.

### 9.5 Training and feedback loop

- Optional `ground_truth` on scans when manufacturers or regulators confirm counterfeits.  
- Offline retraining pipeline; improved models rolled out without changing farmer-facing verdict taxonomy.

---

## 10. Data architecture

### 10.1 Core entities (ER overview)

```mermaid
erDiagram
  MANUFACTURER ||--o{ PRODUCT : offers
  PRODUCT ||--o{ BATCH : has
  BATCH ||--o{ SCAN : verified_by
  SCAN ||--|| VERDICT : produces
  SCAN ||--o{ SCAN_IMAGE : includes
  PRODUCT ||--o{ LABEL_REFERENCE : has

  MANUFACTURER {
    uuid id
    string name
    string api_key_ref
  }
  PRODUCT {
    uuid id
    string regulatory_id
    string display_name
  }
  BATCH {
    uuid id
    string status
    date expiry_date
    string qr_payload_hash
  }
  SCAN {
    uuid id
    timestamp created_at
    string scanned_payload
    string device_hash
  }
  VERDICT {
    string status
    float confidence
    json reason_codes
    json signal_snapshot
  }
```

### 10.2 Retention and privacy

- Minimize farmer PII; anonymous `device_hash` in MVP.  
- Image retention policy (e.g. 90 days) unless flagged.  
- `signal_snapshot` captures registry + CV inputs at decision time for transparency and debugging.

---

## 11. Security architecture

| Area | Approach |
|------|----------|
| Transport | TLS everywhere; HSTS on PWA |
| Ingest | API keys; optional IP allowlist for manufacturers |
| Signed QR | Validate manufacturer signature when present on payload |
| Uploads | Content-type and size limits |
| Rate limiting | Per-IP and per-device on `/verifications` |
| Secrets | Environment/vault injection; never in client |
| Audit | Append-only audit log for scans and ingest changes |
| RBAC | farmer, extension/retailer, manufacturer, admin (phased) |

**Threat note:** Valid QR codes copied onto fake packaging — mitigate with **CV label match**, optional serial tracking, and scan anomaly analytics when serials are unique.

---

## 12. Deployment and environments

### 12.1 Environments

- **dev** — Docker Compose: API, PostgreSQL, Redis, MinIO, mock CV, seed registry  
- **staging** — Managed DB, real CV service, regulator sync sandbox  
- **prod** — Multi-AZ API, read replicas, CDN, production registry feeds  

### 12.2 Reference deployment diagram

```mermaid
flowchart TB
  Users[Mobile users] --> CDN
  CDN --> LB[Load balancer]
  LB --> API1[FastAPI replica]
  LB --> API2[FastAPI replica]
  API1 --> PG[(PostgreSQL)]
  API2 --> PG
  API1 --> Redis
  API1 --> MinIO
  API1 --> CV[CV service]
  Worker[Async worker] --> CV
  Worker --> PG
  SyncJob[Registry sync job] --> PG
  SyncJob --> ExtReg[External product DB]
```

### 12.3 Observability

- Correlation via `verification_id` in structured logs.  
- Metrics: p95 latency, registry hit rate, verdict distribution, CV errors.  
- Alerts: registry sync failure, CV SLA breach, ingest anomalies.

---

## 13. Non-functional behavior under rural constraints

Directly reflects problem statement assumptions:

| Constraint | Design |
|------------|--------|
| Low bandwidth | Image compression; small JSON payloads; CDN for static assets |
| High latency | Parallel registry + CV; partial UI updates |
| Intermittent connectivity | Offline queue — **phase 2** |
| Variable literacy | Icons, simple copy, localized reason text |
| Multilingual | Server codes + client translations |

---

## 14. MVP vs. later phases

| Capability | MVP | Phase 2+ |
|------------|-----|----------|
| QR / barcode scan | Yes | Improved low-light capture |
| Product registry | PostgreSQL + manufacturer ingest + optional regulator sync | Multi-source reconciliation dashboards |
| CV | Embedding similarity + basic OCR | Fine-tuned detectors and classifiers |
| User accounts | Anonymous | OTP + synced history |
| Offline | No | Queued uploads + cached catalog |
| Manufacturer portal | Ingest API only | Web UI, analytics |
| Reporting / enforcement | External links only | In-app suspicious product reports (still not full case management) |

---

## 15. Repository layout (monorepo suggestion)

```text
counterfeit-pesticide-detection/
  docs/
    problemStatement.md
    architecture.md
  frontend/          # React PWA
  backend/           # FastAPI
  ml/                # CV training, ONNX export, reference bank tools
  infra/             # Docker Compose, optional IaC
  shared/            # OpenAPI spec, shared Pydantic/TS types
```

OpenAPI from FastAPI drives the TypeScript client in the frontend.

---

## 16. Architecture decision records (summary)

| ID | Decision | Rationale |
|----|----------|-----------|
| ADR-001 | React PWA over native | Problem statement: basic smartphones, fast reach |
| ADR-002 | FastAPI orchestrator | REST APIs, ML orchestration, OpenAPI |
| ADR-003 | Separate CV service | Scale inference and iterate models independently |
| ADR-004 | PostgreSQL registry + external sync | Matches authoritative registry; integrate don’t replace gov systems |
| ADR-005 | Explicit decision engine | Transparent fusion vs. black-box ML for farmer trust |
| ADR-006 | Conservative cannot-verify | Problem statement accuracy goal |
| ADR-007 | QR/barcode only in MVP | Matches defined technology alignment |

---

## 17. Related documents

- [problemStatement.md](./problemStatement.md) — context, users, scope, success criteria, technology alignment.

Recommended next docs: `api-spec.md`, `decision-engine-rules.md`, `manufacturer-ingest-guide.md`, `ml-model-card.md`.
