# ADR-0017: Password Hashing, Login Protection, and Session Strategy

- **Decision ID:** OD-08
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Additional Manager-proposed decision from this assignment; not listed as an open decision in baseline `docs/SPEC.md` §10. The Charter contains general password-hashing/authentication requirements but no selected algorithm or session policy.
- **Related prior draft:** No OD-08 ADR was found in the baseline. PR #3 ADR-0008/0009 cover different topics and do not resolve this decision.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

The Charter includes authentication, backend-enforced RBAC, password hashing, and audit logging as intended v1 capabilities. The baseline ERD has `users.password_hash`, but the SPEC does not select an algorithm, login throttling policy, or session/token model. OD-08 is therefore treated as an additional Manager-proposed decision, not as an original open decision in the baseline SPEC.

This ADR evaluates Argon2id versus bcrypt, access/refresh token handling, and login rate limiting. It does not define token TTL values or algorithm cost parameters.

## Requirements and constraints

- Never store plaintext passwords or reversibly encrypted passwords.
- Use a password-specific, salted, deliberately expensive password-hashing function.
- Keep session identifiers and tokens out of logs, URLs, analytics, and browser-accessible persistent storage.
- Support explicit logout and server-side revocation where applicable.
- Protect login against online guessing without revealing whether an account exists.
- Keep RBAC enforcement on the backend.
- Do not invent hash cost values, token TTLs, rate-limit windows, thresholds, or lockout durations.

## Options considered

### Option A — Argon2id with opaque server-side browser sessions

Use Argon2id for password hashes and an opaque server-generated session identifier in a secure cookie. Maintain session state/revocation on the server. Rotate the session after authentication and privilege changes; invalidate it server-side at logout.

**Advantages:** Argon2id is the current primary OWASP password-storage recommendation; opaque sessions are straightforward for a browser-only application; immediate revocation and logout are clear; no refresh-token lifecycle is needed for the initial web client.

**Disadvantages:** Requires server-side session storage and cleanup; horizontal scaling needs a shared session store; cookie-based authentication requires CSRF protections; it is less convenient for independent non-browser clients.

### Option B — Argon2id with access token and rotating refresh token

Use Argon2id for password storage. Issue a constrained access token and a refresh token with rotation/reuse detection. Store only a protected representation/hash of refresh tokens server-side; revoke a token family when reuse is detected. For the browser, keep tokens out of localStorage and assess secure HttpOnly cookie handling plus CSRF protection.

**Advantages:** Separates short-use API authorization from session renewal; can support multiple clients; refresh rotation supports replay detection; access-token scope can be minimized.

**Disadvantages:** More components and lifecycle states; refresh-token storage, rotation, reuse detection, revocation, cookie/CSRF behavior, and key management add complexity; a stolen bearer token can still be abused within its validity unless further bound.

### Option C — bcrypt with access and refresh tokens

Use bcrypt for password hashes with the same token controls as Option B.

**Advantages:** Mature ecosystem and broad compatibility with existing systems.

**Disadvantages:** OWASP positions bcrypt mainly as a fallback for legacy situations where Argon2/scrypt are unavailable; bcrypt implementations have input-length considerations; it is not the preferred new-system choice when Argon2id is available.

## Initial Manager recommendation

Recommend **Argon2id** for new password hashes, subject to selecting and benchmarking a maintained implementation on the target environment. Bcrypt should be a compatibility fallback only if Argon2id cannot be supported, not the default preference. No memory/time/parallelism parameters are set here.

For the initial browser-first prototype, recommend **Option A: opaque server-side sessions** because the Charter describes a web client and does not establish mobile or third-party API clients. Keep Option B as a reviewed extension if independent clients become a requirement. If Option B is selected, require restricted access-token privileges, refresh-token rotation or sender-constraining, hashed refresh-token storage, reuse detection, and revocation. RFC 9700 specifies refresh-token rotation or sender-constraining for public clients; it does not supply this project’s TTL values.

For login protection, recommend layered server-side throttling keyed by account identifier and source context, generic error responses, monitoring, and a bounded recovery/cool-off policy. The Owner must approve actual thresholds and windows; permanent account lockout should be avoided unless abuse/availability trade-offs are explicitly reviewed.

## Technical consequences

- `users.password_hash` contains only a versioned password-hash string produced by the selected library.
- Hash parameters must be chosen from current maintained guidance and benchmarked; this ADR deliberately does not set numeric values.
- The server session store (Option A) or refresh-token store/revocation registry (Option B) becomes a security-critical component.
- Authentication/session lifecycle must cover login, logout, password reset/change, account disable, role changes, session rotation, and revocation.
- Rate limiting requires a trusted shared enforcement point if multiple backend instances are introduced.
- CSRF protection must be designed for cookie-authenticated state-changing requests.

## Security and privacy risks

- Weak hash parameters increase offline cracking risk; excessive parameters can create denial-of-service pressure.
- Token/session theft can impersonate a user; secrets must not be logged or exposed in URLs or browser persistent storage.
- Refresh-token replay can extend unauthorized access if rotation/reuse detection is missing.
- Aggressive lockout can be weaponized to deny a legitimate user access; thresholds must be evidence-based and Owner-approved.
- Login messages must not disclose account existence.

## Documents affected

- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§4–6 and 11–12.
- `docs/ERD.md`: USERS `password_hash` and any future session/refresh-token persistence model.
- `docs/ARCHITECTURE.md`: L2/L3 authentication and authorization boundary.
- `docs/SPEC.md`: authentication/security scope if the Owner decides to promote this additional OD into SPEC.

## External references

- OWASP, [Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): Argon2id is recommended for new password storage; bcrypt is described as a legacy fallback where Argon2/scrypt are unavailable.
- OWASP, [Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html): session cookie protections, session rotation, and server-side invalidation.
- IETF, [RFC 9700 — Best Current Practice for OAuth 2.0 Security](https://www.rfc-editor.org/rfc/rfc9700.html): refresh-token replay protection through rotation or sender-constraining for public clients.

## Validation required before implementation

- Passwords are never stored or logged in plaintext.
- The selected hash scheme verifies correctly and upgrades old hashes under an approved migration plan.
- Logout and account disable revoke server-side sessions or refresh-token families.
- Session/token renewal and privilege changes prevent session fixation.
- Login throttling handles repeated failures without revealing whether the account exists.
- Tests cover CSRF, session fixation, token replay (if Option B), revocation, and abuse-related lockout edge cases.
- Numeric cost, TTL, rate-limit, and recovery settings are explicitly approved before implementation.

## Questions requiring Owner decision

1. Approve Argon2id as the primary password-hashing algorithm?
2. Choose opaque server-side sessions for the initial browser client or access/refresh tokens?
3. If tokens are selected, what token format, storage, rotation/reuse, and revocation model is required?
4. What cost parameters and operational benchmark target should apply? No numeric value is selected here.
5. What login rate-limit dimensions, thresholds, window, and recovery policy should apply? No numeric value is selected here.
6. Which deployment assumptions (single instance/shared session store) are in scope for Stage 1?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
