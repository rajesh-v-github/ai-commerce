# 2026-12-12 — Rebrand: SoranoGear / SoranoTech → OfficeGear

## Summary

The platform is fully rebranded from **SoranoGear** *(by SoranoTech)* to **OfficeGear** — *Elevate your workspace*. Every brand reference in code, copy, seeds, docs, and assets has been replaced; the brand tagline is now **“Elevate your workspace.”**

## What changed

- **Copy & docs:** all titles, meta tags, UI strings, AI analyst/copywriter prompts, READMEs, and historical release notes now use OfficeGear (company lockups collapsed from “SoranoGear / SoranoTech” into the single OfficeGear brand).
- **Logo & assets:** new **OfficeGear** wordmark logo (`frontend/src/assets/officegear-logo.png`) with the *Elevate your workspace* tagline replaces `sorano-logo.png`; `frontend/public/favicon.svg` is now an **OG** monogram; `fallback-product.svg` reads `OFFICEGEAR HARDWARE`.
- **Product sub-brands:** `SoranoAudio/Gaming/Carry/Connect/Vision/Work/Compute/Pulse/Volt` → `OfficeGear Audio/Gaming/Carry/Connect/Vision/Work/Compute/Pulse/Volt` (test fixtures follow the same scheme).
- **SKUs:** `SG-*` → `OG-*` across seed SQL, catalog defaults, SKU generators/validators (backend + admin UI), tests, and docs.
- **Code identifiers:** `.sorano-*` / `.sg-*` CSS namespaces → `.officegear-*` / `.og-*` (plus `ogToastFlowIn/Out` keyframes); `soranoLogo` → `officeGearLogo`; `SORANOGEAR_*` prompt constants → `OFFICEGEAR_*`; `sorano-copywriter-v1` → `officegear-copywriter-v1`.
- **Client storage keys:** `sorano_user` → `officegear_user`, `soranogear_cart_v1` → `officegear_cart_v1`.
- **Package name:** `soranogear-ai-commerce` → `officegear-ai-commerce` (root `package.json` / lock).
- **Demo data:** seed support account is now `support1@officegear.example.com`; JWT fallback secret string rotated to `officegear-vercel-fallback-secret-override-in-project-env`.

## Operator follow-ups

- **Vercel project name:** docs reference `officegear-ai-commerce.vercel.app`; rename the Vercel project (`soranogear-ai-commerce`) to make that URL real — or ask and the docs can keep the current URL.
- **`APP_NAME`:** if set in the Vercel env, update it to `OfficeGear Commerce & Support`.
- **Existing browser state:** old localStorage keys are ignored — customers are signed out and carts reset client-side.
- **Existing database rows:** the live Neon database keeps old brand strings, SKUs, and the old support email until re-seeded or patched with a one-time `UPDATE` (happy to prepare it).
- **Sessions:** tokens signed with the previous fallback secret require re-login (use `JWT_SECRET_KEY` in env; the fallback is last-resort only).
