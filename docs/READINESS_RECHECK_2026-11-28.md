# Submission readiness recheck, 28 November 2026

Audited commit: `daf340159dfd1add41248aeb0b710127b424b6c6`.
The application checkout was unchanged from the pushed, passing-CI revision.
This is a follow-up audit, not another implementation change.

**Historical audit verdict before the follow-up fix: not fully ready.**
Two ADK authorization paths remain incomplete. Judge-facing architecture assets
also contain stale facts. These findings do not establish automatic
disqualification, but should be resolved before presenting the project as ready.

## Reproduced authorization findings

### High: authenticated `/run` can target another user's ADK session

KinGuard checks user ownership when an ADK URL contains
`/apps/{app}/users/{user}/...`. It does not apply that identity comparison to the
`user_id` in a `/run` body. The middleware passes only the path and bearer to
`require_adk_session()`.

In an isolated in-memory test, a synthetic family A contact was authenticated
through a controlled Google-identity verifier. A separate synthetic victim
session was created using the documented demo credential solely to prepare the
test fixture. Subsequent requests used A's distinct identity credential:

- Listing the victim's sessions returned **403**.
- Posting `/run` with the victim's `user_id` and existing session ID returned
  **200** and invoked the runner with the victim's identifiers.

`Runner.run_async` was replaced with a no-model async generator to observe the
selected identity without calling a provider. This proves the missing request
authorization boundary; it does not claim that a live model disclosed a record.
The request requires knowledge of a target session ID.

Relevant code: `kinguard/server.py:139`, `kinguard/webauth.py:276` and the
path-specific comparison at `kinguard/webauth.py:294`. `/run_sse` shares the
same application authorization design and also needs request-body ownership
enforcement. The concrete HTTP reproduction above exercised `/run`.

### High: `/run_live` WebSocket bypasses the HTTP authentication middleware

The installed ADK exposes `/run_live` as a WebSocket route. KinGuard lists it
among protected paths but protects those paths with `@app.middleware("http")`.
That middleware does not handle WebSocket scopes.

An actual TestClient WebSocket connection, **without an Authorization header**,
selected the synthetic victim session and received a synthetic event from the
runner. `Runner.run_live` was stubbed, so no provider/model connection occurred.
ADK's host/origin checks do not establish a KinGuard family identity or session
ownership. The application needs a WebSocket authentication/ownership boundary,
or the live route should be disabled if unused.

## Documentation findings

| Item | Evidence | Required correction |
| --- | --- | --- |
| Stale model table | README line 777 still names Gemini 2.5 Flash Lite. | Match the implemented 3.5 Flash Lite default. |
| Stale test counts | README line 939 says 1,272; architecture PNG/PDF and generators say 1,279. | Use a dated verification reference or current evidence, consistently. |
| Generated architecture assets disagree with code | Inspected the README PNG and rendered both PDF pages. They still show Cloud Gemini 2.5 Flash and the older language-detector model. SVG/HTML also retain old model labels. | Fix the generators, then regenerate and visually check every distributed output. Editing only the SVG/HTML leaves the PNG/PDF stale. |
| Configuration checks presented as execution proof | Architecture PDF page 2 labels `/api/firebase-config` and `/api/healthz` as commands proving Firebase/Vertex integration. | Separate configuration/health from actual successful inference. Verification alone also does not prove that Firestore is the selected store. |
| Old unconditional provider wording | PDF page 2 footer says WhatsApp and clinic booking are not simulated. | Distinguish available implementations from configured, verified provider execution for this submission. |
| Submission-period summary lags latest work | DISCLOSURE and PROVENANCE_EVIDENCE stop at 27 November and link older CI. | Add the 28 November initialization, routing, isolation, model and Docker work with its commit and current verification evidence. Older dated evidence is not false, but the submission summary is incomplete. |

The architecture PDF has two rendered, readable pages; the observed issue is
factual accuracy, not missing pages or a rendering failure.

The consolidated judge guide, Windows/Bash setup, seed/demo login, expected
outputs, App Check debug UUID registration, two-person team declaration,
existing-work disclosure, MIT license and third-party inventory are present.
Unknown original folder name/date is explicitly disclosed rather than invented.

## Verification and boundaries

- Re-fetched GitHub Actions for this exact commit: [CI completed successfully](https://github.com/Niss54/KinGuard/actions/runs/46136611083).
- Re-ran targeted browser/intake/hybrid regressions: **15 passed**, 7 dependency
  warnings. These tests did not cover the two newly reproduced ADK gaps.
- The same-commit full run from the immediately preceding remediation remains
  **1,293 passed, 1 skipped**. It was not redundantly rerun for this recheck.
- Both Docker builds, container HTTP checks and the container-backed browser flow
  passed in that same preceding verification; see [remediation evidence](REMEDIATION_2026-11-28.md).
- Inspected README, disclosure, provenance, team/checklist, third-party inventory,
  judge guide, deployment status, architecture sources and generated assets.
- A denied case refresh can retain an old record object in browser memory, but
  the visible Record view is gated by the cleared parent ID. This was not
  classified as a demonstrated record-display leak.
- No real Firebase, Nano, App Check exchange, provider payment, clinic booking,
  production deployment or live clinical data was exercised. The earlier secret
  pattern scan remains limited and is not a security certification.

## External submission requirements

Rechecked the [official rules](https://firebasehybridaihackathon.devpost.com/rules)
and [submission page](https://firebasehybridaihackathon.devpost.com/).

- Select Web/Chrome for the implemented platform. Responsive mobile browser
  layout does not establish Android or iOS native platform integration.
- Demonstrate actual Firebase AI Logic hybrid execution with App Check.
  **Registered debug tokens are explicitly accepted**; production reCAPTCHA is
  not itself a separate contest eligibility requirement.
- Supply the public YouTube functioning-demo video, in English or with English
  subtitles. Keep the presentation within three minutes.
- Submit the completed Devpost entry, include both Nishant Maurya and Avika
  Bansal, and identify Nishant as representative. Copy the accurate existing-work
  and submission-period summary into the entry.
- Provide free working testing access through the end of judging. Hosting is
  encouraged, but a functioning demo/test build is an accepted access route.
- Confirm the remaining eligibility, conflicts, rights and applicable permission
  declarations. The recorded Indian nationality, adult age and student status do
  not independently prove every condition.
- Keep real patient information, secrets and debug credentials out of public
  repository, video and testing instructions.

Submission deadline: **1 December 2026, 03:30 IST** (30 November, 14:00 PST).
Testing access must last through **17 December 2026, 03:30 IST** (16 December,
14:00 PST). Post-deadline repository changes are generally not evaluated unless
the organizers permit them in writing under the rules.

API configuration, live acceptance, deployment and video remain Avika's assigned
handoff. No completed external entry or upload was independently established.


## Follow-up resolution, 28 November 2026

The two reproduced ADK gaps are fixed: run and SSE request identities must match
Google identity; unused WebSocket transports are disabled with close code 1008.
The explicit shared demo credential retains access to synthetic demo sessions.
New regressions verify cross-user rejection, accepted own-user execution, missing
credentials, malformed input and WebSocket refusal. Full suite: **1,298 passed,
1 skipped**, 8 dependency warnings. `ruff check kinguard tests scripts` passes.
A wider `ruff check .` additionally reports 28 pre-existing booker findings;
these are outside the changed authorization code and remain unresolved.

Architecture sources, SVG, HTML, PNG and two-page PDF were regenerated; the PDF
was visually inspected. Static counts were replaced with dated evidence references.
Disclosure includes the 28 November work. API keys, live provider acceptance,
deployment, video and external submission declarations remain pending.
