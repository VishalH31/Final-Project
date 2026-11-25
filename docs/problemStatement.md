# Counterfeit Pesticide Detection Platform for Farmers

## Project overview

This project is a **mobile-first verification platform** that helps farmers in India confirm whether a pesticide product is genuine before use. Farmers scan identifiers on the product package (barcode, QR code). The system checks those identifiers against trusted registries, compares the physical label to expected patterns using computer vision, and returns a clear authenticity result so farmers can avoid counterfeit products that harm crops and waste money.

**Planned technology stack:** React (client), FastAPI (backend APIs), machine learning and computer vision (label and packaging analysis), QR scanning.

---

## Context

Agriculture is a primary livelihood for a large share of India’s rural population. Pesticides and crop protection products are essential inputs, but the supply chain—from manufacturers and distributors to local retailers—is long, fragmented, and difficult for individual farmers to audit.

Reports and industry studies consistently indicate that a **significant share of pesticides in rural markets may be counterfeit, substandard, or mislabeled**—often cited on the order of **30% or more** in vulnerable channels. Counterfeits may contain wrong active ingredients, diluted formulations, fake batch numbers, or copied branding. Farmers typically lack lab equipment or regulatory contacts at the point of purchase; they rely on packaging appearance and dealer trust, which sophisticated fakes can exploit.

When counterfeit pesticides are applied:

- **Crops fail** to respond to treatment or are damaged by harmful substitutes.
- **Input costs** are lost on products that provide no real protection.
- **Residue and safety risks** increase when composition is unknown.
- **Trust in the formal agrochemical channel** erodes, pushing farmers toward unverified sources.

Regulators and manufacturers run enforcement and serialization programs, but **verification at the last mile—on the farm or at the shop—remains weak**. This project targets that gap with technology farmers can use on a basic smartphone.

---

## Problem statement

**Farmers cannot reliably verify pesticide authenticity at the time of purchase or application**, despite widespread counterfeiting that destroys crop value and undermines investment in legitimate crop protection.

Specific pain points:

| Pain point | Description |
|------------|-------------|
| **Opaque supply chain** | Batch and product identity are hard to trace from packet to authorized source. |
| **Visual deception** | Labels and packaging can be copied convincingly without technical verification. |
| **No instant check** | Existing authentication (helplines, manual codes) is slow, inconsistent, or unknown to many users. |
| **High cost of failure** | One bad season or failed treatment has outsized impact on smallholder income. |

**We are solving:** the lack of a **fast, trustworthy, field-usable** way to answer: *“Is this specific package a genuine, registered product?”*

---

## Target users and stakeholders

- **Primary users:** Small and medium farmers in rural India who buy pesticides locally and use mobile devices (often Android).
- **Secondary users:** Agricultural extension workers, cooperative staff, and retailers who want to reduce liability and build trust.
- **Stakeholders:** Licensed manufacturers and distributors (serialization and registry data), regulators (registered product databases), and NGOs or government programs promoting safe inputs.

The product should assume **low bandwidth**, **variable literacy**, and **need for simple outcomes** (e.g., genuine / suspicious / cannot verify) rather than raw technical dumps.

---

## Proposed solution (vision)

A **Counterfeit Pesticide Detection Platform** that combines:

1. **Identifier capture** — Scan barcode, QR on the package via the mobile app (React).
2. **Registry cross-verification** — Backend (FastAPI) validates codes against an authoritative registry of legitimate batches and products.
3. **Label consistency analysis** — Computer vision and ML compare captured label images (layout, logos, text regions, color patterns) to reference templates or models trained on authentic vs. suspect packaging.
4. **Unified risk signal** — Merge registry results, CV scores, and optional manual inputs into a farmer-facing verdict with short guidance (e.g., contact dealer, report, do not apply).

```mermaid
flowchart LR
  Farmer[Farmer mobile app] --> Scan[Scan QR / barcode]
  Scan --> API[FastAPI backend]
  API --> Registry[Product registry]
  API --> CV[CV / ML label analysis]
  Registry --> Decision[Authenticity decision]
  CV --> Decision
  Decision --> Farmer
```

This is not a replacement for laboratory analysis or formal enforcement; it is a **practical first line of defense** at the edge of the supply chain.

---

## Goals and success criteria

- **Accuracy:** High confidence on clear registry hits and strong label matches; conservative “cannot verify” when data or image quality is insufficient.
- **Speed:** Results within seconds on typical rural network conditions (with offline-tolerant design as a future enhancement).
- **Usability:** Minimal steps from scan to answer; support for local languages where feasible.
- **Trust:** Transparent reasons when possible (e.g., “code not in registry” vs. “label mismatch”).
- **Scalability:** Architecture that can ingest manufacturer batch data and improve CV models over time.

---

## Scope boundaries (initial)

**In scope:**

- Mobile scanning workflow and result display.
- API integration for registry lookup and image upload for CV checks.
- MVP authenticity rules combining registry + basic label analysis.

**Out of scope for early phases (unless explicitly added):**

- Full regulatory case management or legal enforcement.
- Replacement for government-only registration systems (we integrate or mirror, not redefine law).
- Chemical composition testing in the field (no lab-in-a-phone claim).

---

## Technology alignment

| Layer | Role |
|-------|------|
| **React** | Responsive mobile web or hybrid app UI for scan, history, and education. |
| **FastAPI** | REST (or similar) APIs for auth, scans, registry proxy, and ML inference orchestration. |
| **ML / Computer Vision** | Label detection, OCR-assisted checks, similarity to authentic references, anomaly flags. |
| **QR / Barcode** | Primary user-facing capture of product identity. |

---

## Summary

Counterfeit pesticides in rural India create **crop loss, financial harm, and safety uncertainty** for farmers who have no practical way to verify products on the spot. This platform aims to **protect crops and farmer investment** by combining **digital identity checks** and **visual label analysis** into a single, accessible verification experience—built on React, FastAPI, ML/CV, and modern scanning plus registry technology.   
