# Sheet Builder / Djungo Builder

Build reusable data management and consultation applications from Google Sheets URLs or exported spreadsheets.

## Current checkpoint — 2026-12-25 (F56.M5.5 REV03 / Personal functional closure)

- Personal functional acceptance reported by the owner: native onboarding, schema updates, dropdown utility, connection repair, saved views with dynamic preview, cross-app catalog, reserved view protection and recovery, read-only publications with dynamic filtering and sorting, optional hidden embed settings.
- Reference regression: 133 Python tests and 13 JavaScript scripts passed on the reconstructed source tree with test doubles. Actual owner machine, deployed GAS and staging still require release verification. Google Sites embedding is blocked by the browser for local loopback; HTTPS Cloud embedding remains an acceptance requirement.
- Source-only Personal baseline must be archived/verified separately. The Builder 3+3 checkpoint is documentation only; do not deploy Personal, update GAS or modify production in this step.
- Next: functional parity on separate Hetzner Cloud staging; migration and tenant isolation; temporary demo sessions; Windows/Linux/Android Personal packaging, Cloud PWA, GAS minimization/obfuscation. Apple excluded. Google Apps Script remains the backend; Sheets API/OAuth replacement is excluded.
- See [HANDOVER](HANDOVER.md), [technical manual](docs/MANUALE_TECNICO.md), [Personal user guide](docs/DJUNGO_PERSONAL_USER_GUIDE.md).

## Historical checkpoint — 2026-12-22 (F56.M5.3 REV02 / Personal native schema)

- **Builder:** last owner-verified Ubuntu/GitHub/Hetzner staging checkpoint was `9cf0fc5` (20 December: service active, HTTP 200). This new checkpoint adds a narrowly scoped shared Review change: presentation preferences for calculated fields, while preserving the protected technical ID. Verify the new commit and staging before claiming synchronization.
- **Personal:** separate experimental desktop application in `~/Scrivania/djungo-test/djungo-f56-m5`, candidate F56.M5.3 REV02, accepted positively by the owner after the GUI refinements. Guided setup, independent local application registrations, draft recovery, authenticated native creation and schema update from Google Sheets; XLSX is no longer needed for these native flows.
- Google Sheets is the data source; GAS editor, deployed web app and bundled template are distinct. Personal M5.2 REV04 supplies authenticated `source` and `schema`; M5.3 updates local configuration only. No GAS redeployment is required for M5.3. The separate menu-from-values utility has been tested by the owner but is not yet incorporated into the bundled onboarding GAS.
- Personal automated reference tests: 115 Python tests and 9 JavaScript test scripts passed (22 December), using simulated GAS. Actual Places / Strange Places user acceptance was positive; full real-sheet CRUD and deployment equivalence remain to be verified.
- Release boundary: consolidate Builder sources and the three documents via existing `checkpoint.sh` / staging; retain a separate source-only Personal archive and reconcile the GAS editor separately. Do not copy credentials, registries, XLSX data or user profiles to GitHub or Hetzner.

See [HANDOVER](HANDOVER.md) and [technical manual](docs/MANUALE_TECNICO.md). Lower dated sections are historical.

## Historical checkpoint — 2026-12-20 (F56.M4 / Builder Online integration)

- **Hosted Sheet Builder:** local functional HEAD `efc4f31` on `level-b-persistent-backend`, matching the local tracking ref. Includes `c3de50e` (Online indicator), `9c7ff04` (explicit return to Personal) and `efc4f31` (confirmation only for unsaved review changes). Last reported Hetzner check: same commit, service active. Final remote and documentation synchronization is still to be verified.
- **Djungo Personal:** separate experimental desktop runtime, F56.M4.3A REV06 candidate, in `~/Scrivania/djungo-test/djungo-f56-m4`. No local Git repository detected on the owner's machine. The Personal source tree is not deployed to Hetzner as part of this Builder checkpoint.
- Personal connects to the owner's Google Apps Script web app using an authenticated HTTPS POST/JSON protocol; the Google Sheet remains the data source. The local Home, configuration, CRUD and consultation work with the Personal runtime, not the hosted Builder's application registry.
- M4 adds authenticated source discovery, explicit additive schema activation from an XLSX export, retained field preferences, local XLSX path reuse (native selection only), a single import bar with drag/drop, and managed Online Builder navigation. The owner reported successful source discovery and visible new fields; graphical acceptance of the latest import bar was positive. A complete regression pass and a reproducible Personal release package are still pending.
- Online and Personal modes are distinct. A mode label is informational, not access control. The Online Builder has not acquired password protection in this checkpoint.
- Next: consolidate the three documents, verify Ubuntu/GitHub/Hetzner staging alignment, then archive/version Personal M4 separately. F56.M5 is a first-run guided creation flow from the desktop icon, including bundled GAS code and manifest; it is not yet a delivered feature.

See [HANDOVER](HANDOVER.md) for precise evidence, remaining tests and release boundaries, and the [technical manual](docs/MANUALE_TECNICO.md) for implementation details. The F61/F62 baseline below remains valid historical context.

## Historical checkpoint — 2026-12-12

Functional baseline: `425c7d324950819809a6f78cfa1e78f524c7dd7c`. Builder sources synchronized across Ubuntu, GitHub and Hetzner staging; service active, HTTP 200. F61/F62: 21 automated tests passed; F62 user acceptance: 7/7. F61 column-width persistence accepted with remaining improvements. See [operational handover](HANDOVER.md), [technical manual](docs/MANUALE_TECNICO.md) and [user guide](docs/DJUNGO_USER_GUIDE.md). Older dated sections below are historical.

F57: IT/EN localization. F58: additive schema evolution. F59: XLSX-only import and enum validation. F60: approved structural revisions and configuration snapshots. F61: multiline fields, help text and column preferences. F62: bidirectional navigation and simplified user mode.

For persistent apps use `/application/SLUG/index.html` (data management) or `/application/SLUG/viewer.html` (consultation). Append `?mode=user` for a simplified interface; Alt+Shift+D restores full mode. This is presentation only, not authorization. F63 saved views are planned, not implemented. GAS editor remains authoritative; the local and Hetzner copies match the December 11 checksum. No new direct editor/deployment comparison was performed.

Use selective commits and fast-forward staging deployment; preserve uncommitted runtime data and generated artifacts. Documentation and ProjectOps consolidation precede F63.

The project generates a portable mini application composed of:

- `index.html` — CRUD/admin frontend
- `viewer.html` — consultation frontend (not an authorization boundary)
- `codice.gs` — Google Apps Script backend

The guiding principle is portability:

- generated files remain readable
- the spreadsheet remains owned by the user
- the frontend can be published anywhere
- Apps Script acts as a lightweight backend layer
- the Flask proxy avoids exposing sensitive backend data in the browser

---

# Live instance

https://builder.sgbh.org/generate.html

---

# Current architecture

## Frontend flow

### `docs/generate.html`

Main entry point.

Responsibilities:

- upload spreadsheet source files
- restore/open last generated app
- start parser flow
- open review/configuration phase

---

### `docs/review.html`

Frontend configuration editor.

Responsibilities:

- review detected spreadsheet structure
- edit labels
- configure visible columns
- configure enum colors
- generate final application assets

This page is intentionally separated from the runtime CRUD viewer.

---

### `docs/app_ready.html`

Delivery and backend connection page.

Responsibilities:

- download generated files
- connect Apps Script backend
- register backend inside the secure Flask proxy
- open the final CRUD application

---

## Generated application

### `index.html`

Generated CRUD/admin frontend.

Responsibilities:

- insert
- update
- delete
- load record by ID
- embedded viewer preview

The embedded viewer is intentionally simplified.

Frontend customization is delegated to `review.html`.

---

### `viewer.html`

Read-only data viewer.

Responsibilities:

- render spreadsheet rows
- enum coloring
- table visualization
- filtering/search when used standalone

---

### `codice.gs`

Google Apps Script backend.

Responsibilities:

- spreadsheet CRUD
- JSON responses
- lightweight API layer

---

# Backend/runtime

## `server.py`

Main Flask runtime.

Responsibilities:

- secure Apps Script proxy
- generated file serving
- app registry
- generation API
- session handling

---

## `wsgi.py`

WSGI entry point used by gunicorn.

---

# Pipeline

## `pipeline/build_all_from_input.py`

Rebuilds generated application assets from example spreadsheet input.

Used mainly for local development and regression testing.

---

## `tools/publish_to_docs.py`

Publishes generated runtime assets into the `docs/` folder.

---

# Current UX flow

## First setup flow

```text
generate.html
→ upload spreadsheet files
→ review.html
→ customize labels/colors
→ Generate final app
→ app_ready.html
→ connect backend
→ index.html?app=...

## Existing app flow

```text
generate.html
→ Open last app
→ index.html?app=...
→ Customize labels and colors
→ review.html?returnApp=...
→ Generate final app
→ automatic return to CRUD
```

This allows progressive frontend customization without repeating the deployment flow.

---

# Local development flow

Start from the project root:

```bash
cd ~/Scrivania/sheet-builder
```

Validate Python files:

```bash
python -m py_compile server.py generators/builder_generators.py
```

Rebuild generated assets from the example spreadsheet:

```bash
python pipeline/build_all_from_input.py examples/case_001
```

Publish generated files into `docs/`:

```bash
python tools/publish_to_docs.py
```

Start the local Flask runtime:

```bash
python server.py
```

Open:

```text
http://127.0.0.1:5000/generate.html
```

---

# Production runtime

Current production stack:

- Flask
- gunicorn
- nginx
- systemd
- Hetzner VPS

The public runtime is served from:

```text
https://builder.sgbh.org
```

---

# Deployment philosophy

The project intentionally separates:

```text
configuration flow
```

from:

```text
runtime CRUD flow
```

This keeps the generated CRUD application lightweight while centralizing UI customization inside the review/configuration editor.

---

# Djungo principle

```text
Spreadsheet → Portable App
```

The generated application should remain:

- understandable
- editable
- portable
- self-hostable
- independent from proprietary SaaS lock-in

## CHECKPOINT GS-125 — 2026-11-16

The current local development checkpoint includes:

- Public Google Sheets URL import and worksheet discovery,
  without requiring Google Drive/Sheets OAuth.
- Shared persistent Google Apps Script backend, deployed as
  version 15 on the existing deployment.
- Remote Viewer pagination, global search and sorting.
- Stable record IDs independent of physical spreadsheet rows.
- Display-safe handling of Google Sheets Date values in
  `view` and `getById`.
- Persistent partial-update behavior that skips unchanged
  cells, including cells formatted as dates or times.
- Real CRUD and cell-preservation regression checks passed.

Relevant files include `server.py`,
`generators/google_sheet_source.py`,
`generators/builder_generators.py`, `docs/generate.html`,
and `google/DjungoBackend.gs`.

**Release status:** local source changes still require curated
Git commit, GitHub synchronization, Hetzner staging deployment,
and post-deployment verification. Production is out of scope.

Historical sections above describe earlier project states and
should not be interpreted as the latest release checkpoint.

## Remote column filtering — GS-178 (2026-11-17)

The generated Viewer supports per-column Tabulator header filters
with server-side filtering across the complete Google Sheet,
not only the currently loaded page.

Global search, remote sorting and remote pagination remain available.
Column definitions derive dynamically from the spreadsheet headers;
no dataset-specific column names are hardcoded.

Architecture: Tabulator 6.4 -> Flask proxy -> persistent Google
Apps Script backend -> Google Sheets.

Release checkpoint:
- GAS existing web-app deployment: version 16.
- Source commit: `7468f9e`.
- GitHub and Hetzner staging synchronized.
- Staging runtime Viewer updated and browser-tested.
- Production unchanged.

Generated runtime HTML files are protected artifacts:
deploying the generator does not automatically replace an
already generated Viewer. GAS deployment is managed separately.

## Current development status — 2026-11-25

### Google Sheets workflow

Djungo supports Google Sheets URL import and an alternative
file-based import workflow.

The intended experience is:

Google Sheet -> Import -> Read-only Preview ->
Customize -> Activate -> Persistent CRUD application.

The spreadsheet remains the primary data source.

### Internationalization

English and Italian localization is implemented through
a shared JavaScript engine and JSON dictionaries:

- `docs/i18n/i18n.js`
- `docs/i18n/en.json`
- `docs/i18n/it.json`

The selected language is stored in browser localStorage.

Generate and Review have been localized and browser-tested.
Review also supports dynamically generated translations.

Localization of the generated Preview, CRUD interface and
Viewer remains under development.

Spreadsheet values, original column names and user-defined
labels are not translated.

### Navigation and persistent applications

Review provides simplified navigation with Home Djungo,
Save changes and Exit without saving.

The CRUD/Preview generator now includes Home Djungo.
Its presence has been verified in a persistent application.

Full browser testing of unsaved-change navigation safeguards
and all Review entry paths remains open.

Persistent application HTML is generated dynamically by
Flask using the current Python generator and the saved
application configuration.

### Release status

F44-F48E changes are implemented locally and have not yet
been declared synchronized with GitHub and Hetzner staging.

The deployed Google Apps Script project remains the
authoritative backend source. GAS deployment is separate
from the Flask/Git release process.

Protected runtime data and generated artifacts must not
be overwritten by deployment.

Production is excluded from the current release.

## Release candidate — 2026-12-03 (F49–F51B)

The local Builder release candidate includes the F49 geographic field
(`displayType: geo`), F50 recently used persistent applications on the Home
page and the approved F51B visual theme.

F49.3C.3 integrates Photon address geocoding in both CRUD and Viewer.
Valid decimal coordinates open directly in Leaflet without requesting Photon.
Text addresses are queried only upon an explicit map request; multiple
matches are presented for user selection. On failure, the external
OpenStreetMap search remains available. The original Sheet value is not
rewritten by map preview.

GeoTest persistent-application personalization, CRUD geocoding and Viewer
mapping were accepted in the local browser. Automated checks: 7 map UI,
8 Photon adapter and 10 geocoder tests passed (25 in total). The generator
was also checked for embedding the modules in both generated HTML pages.
These are local acceptance results, not evidence of remote deployment.

The authoritative GAS source remains in the Google Apps Script editor;
`google/DjungoBackend.gs` is its manually synchronized, version-controlled
local copy (1,554 lines on 2026-12-03). The active GAS deployment was
reported as version 16, dated 2026-11-16; editor/deployment equivalence
must not be inferred solely from the Git status.

Release scope is Ubuntu -> GitHub -> Hetzner staging using the existing
`checkpoint.sh` / `publish.sh` automation. Do not deploy GAS, runtime
registries, generated artifacts or the postponed F52 Theme Studio feature.
Run dry-runs and confirm the remote preflight before authorizing deployment.
