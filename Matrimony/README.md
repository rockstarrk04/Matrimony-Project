# Bondly - Matrimonial Match Platform

[![Django](https://img.shields.io/badge/Django-6.1.3-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.15-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Tests](https://img.shields.io/badge/Tests-15%20passing-brightgreen)](#verification)

Bondly is a Django-based matrimonial discovery platform that helps users create profiles, discover compatible members, express interest, manage partner preferences, block or report profiles, and control profile visibility.

> **Current release status:** The core MVP has been implemented, but it is **not 100% production-ready**. The release blockers and business-rule defects listed below must be resolved before launch.

---

## Table of Contents

- [Core Features](#core-features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Data Model](#data-model)
- [Local Setup](#local-setup)
- [MVP Readiness](#mvp-readiness)
- [Audit Findings](#audit-findings)
- [Verification](#verification)
- [Remaining MVP Work](#remaining-mvp-work)
- [Future Scalability Roadmap](#future-scalability-roadmap)
- [Security Checklist](#security-checklist)
- [Deployment Checklist](#deployment-checklist)

---

## Core Features

### Account and Profile

- Custom Django user model
- Registration and login
- First name, last name, username, email, phone number, date of birth, gender, and age
- Editable account details
- Profile photograph upload
- Matrimonial profile with religion, caste, height, marital status, education, occupation, income, location, and biography
- Profile activation and deactivation
- Logged-in profile overview

### Discovery and Matching

- Active-profile discovery
- Search by name
- Filters for gender, religion, city, and marital status
- Partner-preference-based recommended matches
- Age-range matching derived from date of birth
- Blocking applied to discovery and detail views

### Interests and Safety

- Send interest to another member
- Pending, accepted, and rejected interest states
- Received and sent interest pages
- Accept or reject received interests
- Block and unblock users
- Blocked-profiles page
- Report active profiles
- Pending/report status support

---

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Django 6.1.3 |
| Language | Python 3.15.2 |
| Database | SQLite (development) |
| Authentication | Django Authentication and session framework |
| Forms | Django ModelForms |
| Frontend | Django templates, HTML, and CSS |
| Media | Django ImageField / local filesystem |
| Tests | Django TestCase |

---

## Project Structure

```text
Matrimony/
├── authen/                 # Registration, login, account, password, and profile image
├── userinformation/        # Matrimonial profile creation and visibility
├── dashboard/              # Overview, discovery, and profile detail
├── connections/            # Interests, blocking, reporting, preferences, matches
├── config/                 # Django settings, root URLs, ASGI, and WSGI
├── templates/              # Shared layout and navigation templates
├── static/                 # Shared styles
├── media/                  # Uploaded profile images
├── db.sqlite3              # Local development database
└── manage.py
```

---

## Data Model

| Model | Responsibility |
|---|---|
| `CustomUser` | Authentication identity and personal details |
| `ProImage` | One profile image per user |
| `MatrimonialProfile` | Religion, education, occupation, location, biography, visibility |
| `Interest` | Sender, receiver, and pending/accepted/rejected status |
| `BlockedUser` | Directional user-block relationship |
| `Report` | Report reason, description, and moderation status |
| `PartnerPreference` | Match age, gender, religion, marital-status, and city preferences |

Key database constraints include:

- One profile image per user
- One matrimonial profile per user
- One partner-preference record per user
- One interest per sender/receiver pair
- One block record per blocker/blocked pair

---

## Local Setup

### 1. Create and activate a virtual environment

```powershell
cd Matrimony
python -m venv myenv
.\myenv\Scripts\Activate.ps1
```

### 2. Install dependencies

No dependency manifest is currently committed. The confirmed runtime dependencies are Django and Pillow:

```powershell
python -m pip install django pillow
```

### 3. Apply database migrations

```powershell
python manage.py migrate
```

### 4. Create an administrator account

```powershell
python manage.py createsuperuser
```

### 5. Start the development server

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

---

## MVP Readiness

### Functional areas implemented

| Area | Status | Assessment |
|---|---|---|
| Registration and login | Implemented | Functional, with security corrections needed |
| Account profile editing | Implemented | Authentication guards added |
| Matrimonial profile | Implemented | Core fields and visibility work |
| Profile discovery | Implemented | Blocking and filters are partly inconsistent |
| Recommended matches | Implemented | Release-blocking gender bug found |
| Interest workflow | Implemented | Needs race-safety and conversation/match UX review |
| Blocking | Implemented | One discovery-block bug found |
| Reporting | Implemented | Needs moderation workflow and stronger validation |
| Partner preferences | Implemented | Needs value normalization and validation |
| Password change | Implemented | Needs login guard verification |
| Password recovery | Partially implemented | Unsafe and not suitable for production |

### Release verdict

**Core MVP implementation: approximately 85% complete.**

The project demonstrates the complete vertical flow for basic profile discovery and interest interactions, but the score is not 100% because:

- Critical authentication and password-recovery gaps remain.
- The partner-preference match flow has a type/value mismatch.
- Several user-facing views lack authorization guards.
- Block filtering is inconsistent in one discovery view.
- Production configuration is incomplete.
- Dependency and environment files are not reproducible.
- Admin moderation and operational tooling are not connected.
- Test coverage is concentrated on basic visibility and account behavior.

**Do not treat the current build as 100% launch-ready.**

---

## Audit Findings

### Critical

#### 1. Password recovery bypasses normal security

**Location:** `authen/views.py`

The forgotten-password flow accepts a username, stores it in a module-global variable, and lets anyone set a new password without email verification, signed reset tokens, or a time limit.

**Risk:** Account takeover.

**Required fix:** Replace the flow with Django's password reset framework, email a signed reset URL, invalidate old reset links as appropriate, and remove the global username state.

#### 2. Several views are not protected by login decorators

**Locations:** `authen/views.py`, `userinformation/views.py`, `connections/views.py`

The following flows require review or explicit `@login_required` protection:

- `update_password`
- `update_profile`
- `create_profile`
- `updateprofile`
- `unblock_user`

Some calls may produce an anonymous-user error or expose unintended behavior instead of redirecting to the configured login URL.

#### 3. Hard-coded secret key and development settings

**Location:** `config/settings.py`

The repository contains a development `SECRET_KEY`, `DEBUG = True`, and permissive wildcard behavior only under debug mode.

**Required fix:** Load `SECRET_KEY`, `DEBUG`, database, host, CSRF, email, media, and static settings from environment variables. Generate a new key for every environment.

### High

#### 4. Partner gender preference mismatch - resolved

**Locations:** `connections/models.py`, `connections/views.py`

`CustomUser.gender` is an integer field (`1`/`2`) and the partner preference stores string choices, including `FEMALE` instead of `Female`. `matches()` compares `user__gender` against the preference string.

**Resolution:** `PartnerPreference.preferred_gender` now uses the same integer gender values as `CustomUser.gender`, with `0 = Any`, `1 = Male`, and `2 = Female`. Existing values are normalized by migration.

#### 5. Reverse block filtering - resolved

**Location:** `dashboard/views.py`

In `browse_profiles()`, users who blocked the current member are not correctly excluded because the view queries `blocked_id` instead of `blocker_id`.

**Resolution:** Profile discovery now excludes both profiles blocked by the current member and profiles belonging to members who blocked the current member.

#### 6. Email setting is misconfigured

**Location:** `config/settings.py`

The project defines `MAILERS` rather than Django's `EMAIL_BACKEND`.

**Impact:** Production password recovery and notifications will not send through the intended backend.

#### 7. Logout is exposed as a GET-based custom action

**Location:** `authen/views.py`

The logout URL performs a state-changing action without Django's POST logout pattern.

**Required fix:** Render and submit a POST logout form, or use Django's logout view with POST protection.

#### 8. User age and date of birth can become inconsistent

**Locations:** `authen/models.py`, `authen/forms.py`

The system stores a separate `age` field and `date_of_birth`. Registration/update can change one without recalculating the other.

**Required fix:** Prefer date-of-birth as the source of truth and derive/display age instead of storing duplicate mutable age data.

### Medium

#### 9. Interest creation race - resolved

**Location:** `connections/views.py`

The exists-check is followed by a separate create call. Concurrent requests can both pass the check.

**Resolution:** Interest creation now uses `get_or_create()`. A pending-report database constraint and transaction-safe report save also prevent common duplicate-report races.

#### 10. Phone number validation is not enforced

**Location:** `authen/models.py`

The field allows a 10-character string but does not require digits or a valid number format.

**Required fix:** Add a phone validator and country-code strategy.

#### 11. Application-level report and interest rules need stronger enforcement

- Report deduplication is not protected by a database constraint.
- Interest responses can only be Pending/Accepted/Rejected; no updated timestamp is recorded.
- There is no moderation SLA or admin workflow.

#### 12. Partner preference validation is incomplete

**Location:** `connections/forms.py`

The form checks minimum `< 18` and minimum <= maximum, but it does not cap both values at an agreed upper bound.

**Required fix:** Define and test supported age limits consistently in the model and form.

#### 13. Admin interfaces are not configured

**Locations:** `authen/admin.py`, `userinformation/admin.py`, `connections/admin.py`

None of the custom models are registered for moderation or support workflows.

#### 14. Model validation is not universally applied

The `validate_age()` validator is attached to `date_of_birth`, but direct model-level `.save()` calls do not run Django model `full_clean()` automatically.

**Required fix:** Add form validation consistently and enforce invariant validation in the application/service layer.

### Low / Maintainability

- Typo: `Harrassment` in report choices.
- Typo: `repoted` in the `Report.__str__` method.
- Typo: "interesr" and "Prefrence" in user-facing copy.
- Multiple `import *` usages reduce static clarity.
- Some views have duplicate or unnecessary decorators.
- Search/religion/marital status filter values are not centralized.
- No pagination exists for discovery or interest lists.
- No database indexes beyond primary keys and automatic foreign-key indexes.
- No dependency manifest or `.env.example`.
- The SQLite database and uploaded media should not be production deployment sources.
- Existing tests do not cover matching, interests, reporting, blocks, password flows, or unauthorized access.

---

## Verification

The following commands were run on 28 November 2026.

### Django system check

```powershell
python manage.py check
```

**Result:** `System check identified no issues (0 silenced).`

### Migration consistency

```powershell
python manage.py makemigrations --check --dry-run
```

**Result:** `No changes detected`

### Test suite

```powershell
python manage.py test
```

**Result:** 15 tests passed.

Current tests cover:

- Adult-age validation
- Future and under-age DOB rejection
- Custom registration fields
- Profile update fields
- Hidden-profile exclusion
- Hidden-profile detail 404 behavior
- CSRF-backed profile visibility toggling
- Block/unblock behavior
- Authentication guards
- Partner gender matching
- Reverse blocking
- Duplicate interest prevention
- Invalid phone-number validation

Test coverage does not yet verify all critical business logic or authorization boundaries.

---

## Remaining MVP Work

### P0 - Release blockers

- [ ] Replace unsafe password recovery with signed email reset tokens.
- [x] Add login guards to account/profile mutation views.
- [ ] Load secret and environment-specific settings from environment variables.
- [x] Fix partner-preference gender model/value mismatch.
- [x] Fix reverse-block filtering in discovery.
- [ ] Correct the email backend setting.
- [ ] Convert logout to a CSRF-protected POST action.
- [ ] Remove or derive the duplicate mutable `age` field.
- [x] Add initial authorization and P0 matching/block/interest regression tests.

### P1 - MVP quality

- [ ] Add a complete test suite for registration, profile, interests, blocking, reports, preferences, and matching.
- [x] Add Django admin registration for all models.
- [ ] Add pagination to discovery and interest lists.
- [ ] Add a moderation queue and report-resolution workflow.
- [ ] Centralize gender, religion, marital-status, and status constants.
- [ ] Normalize and validate phone, city, and age inputs.
- [ ] Improve the forgotten-password UI and authenticated password-change UX.
- [ ] Add error handling for duplicate interest/block/report races.
- [ ] Add `requirements.txt` or `pyproject.toml`, `.env.example`, and `.gitignore`.
- [ ] Add a production-capable storage strategy for images.

### P2 - MVP hardening

- [ ] Add account email verification.
- [ ] Add rate limiting for login and password reset.
- [ ] Add audit timestamps for profile status, interests, reports, and blocks.
- [ ] Add privacy controls and consent copy.
- [ ] Add accessibility and mobile UX testing.
- [ ] Add basic observability and operational logging.

---

## Future Scalability Roadmap

### Phase 1 - Matching quality

- Compatibility scoring
- Weighted preference matching
- Distance and region ranking
- Match explanations
- Recommendation history
- Mutual-match detection

### Phase 2 - Communication

- Real-time private messaging
- Read receipts and conversation controls
- Messaging rate limits
- Media sharing
- Voice/video call integration
- Email and push notifications

### Phase 3 - Trust and safety

- Identity verification
- OTP/phone verification
- Selfie or document verification
- Automated and manual moderation
- Suspicious-account signals
- Appeal and report-resolution states
- Audit trails

### Phase 4 - Product scale

- Mobile applications
- API-first Django REST Framework backend
- Search indexing with PostgreSQL or Elasticsearch
- Redis caching and Celery background jobs
- Object storage for media
- CDN delivery
- Full-text profile search
- Multi-region language and culture support

### Phase 5 - Platform operations

- PostgreSQL as the primary database
- Horizontal application scaling behind a load balancer
- Async task queues
- Metrics, tracing, and centralized logging
- Feature flags and controlled rollouts
- Automated backups and disaster recovery
- Data retention and account-deletion workflows

---

## Security Checklist

Before production launch:

- [ ] Rotate `SECRET_KEY` and move all secrets to environment variables.
- [ ] Set `DEBUG=False`.
- [ ] Configure an exact `ALLOWED_HOSTS` list.
- [ ] Configure exact CSRF trusted origins.
- [ ] Add HTTPS/HSTS configuration.
- [ ] Replace password recovery with Django password-reset views and email.
- [ ] Protect every account and profile mutation endpoint.
- [ ] Add login, reset, and report rate limiting.
- [ ] Store uploads outside public application code.
- [ ] Restrict file types and image dimensions.
- [ ] Add security headers and a CSP.
- [ ] Register and restrict Django admin access.
- [ ] Add automated security and dependency scans.

---

## Deployment Checklist

- [ ] Replace SQLite with PostgreSQL.
- [ ] Define an immutable, reproducible dependency manifest.
- [ ] Add environment configuration.
- [ ] Configure WhiteNoise or a static-file/CDN provider.
- [ ] Configure S3 or an equivalent media backend.
- [ ] Configure production email.
- [ ] Run migrations during controlled deployments.
- [ ] Collect static files.
- [ ] Add HTTPS and domain configuration.
- [ ] Configure backups and database restore tests.
- [ ] Add health checks and monitoring.
- [ ] Run migrations, tests, system checks, and static checks in CI.
- [ ] Verify media upload, password reset, authentication, and moderation flows.

---

## Conclusion

Bondly has a credible feature base for a matrimonial MVP: registration, account management, detailed profiles, discovery, preferences, interests, blocking, reporting, and profile visibility. The main gap is **release hardening**, not basic feature implementation.

Once the P0 blockers are fixed and covered by tests, the project can progress from a prototype-quality MVP to a controlled production pilot.
