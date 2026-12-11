# Test Report — TicketFlow Event Ticket Booking System

## Summary

| Suite | Runner | Result | Duration | Coverage |
| --- | --- | --- | --- | --- |
| Backend API & Business Rules (`backend/tests`) | `pytest` 9.2.0 (`pytest-cov` 7.1.0) | **27 passed, 0 failed** | 19.40s | **97%** (560 stmts, 17 missed) |
| Frontend React Components (`frontend/src/test`) | `vitest` 2.1.9 (`@testing-library/react`) | **6 passed, 0 failed** | 4.60s | — |
| Frontend Production Build | `tsc -b && vite build` | **Passed** | 3.58s | — |

---

## Backend Test Suite (`pytest -vv --cov=app --cov-report=term-missing`)

All backend tests run against an isolated file-backed SQLite database per test (`tmp_path / "test_ticket_booking.db"` with `PRAGMA foreign_keys=ON`).

### Passing Test Cases (27 / 27)

- **Authentication (`tests/test_auth.py`) — 8 passed**
  - `test_register_user_successfully`
  - `test_register_duplicate_email_fails`
  - `test_register_cannot_escalate_role_to_admin`
  - `test_register_invalid_payload_fails`
  - `test_login_valid_credentials_returns_jwt`
  - `test_login_invalid_password_returns_401`
  - `test_login_unknown_email_returns_401`
  - `test_protected_endpoint_requires_valid_token`
- **Events CRUD & Search (`tests/test_events.py`) — 9 passed**
  - `test_events_endpoints_require_authentication`
  - `test_regular_user_cannot_create_update_or_delete_events`
  - `test_admin_creates_event_successfully`
  - `test_duplicate_event_code_rejected_on_create`
  - `test_create_event_invalid_fields_rejected`
  - `test_list_upcoming_events_excludes_past_and_sorts_chronologically`
  - `test_search_events_by_name_venue_category_date_and_price`
  - `test_update_event_and_unique_code_enforcement`
  - `test_delete_event`
- **Bookings, Seat Replenishment & Cancellation (`tests/test_bookings.py`) — 9 passed**
  - `test_bookings_endpoints_require_authentication`
  - `test_book_tickets_successfully_and_preserve_booking_price`
  - `test_book_invalid_ticket_counts_rejected_without_changing_seats`
  - `test_cannot_book_past_event`
  - `test_admin_adds_seats_and_regular_user_forbidden`
  - `test_cancel_booking_restores_seats_and_rejects_double_cancel`
  - `test_only_booking_owner_can_cancel_and_only_before_event_starts`
  - `test_my_bookings_only_returns_logged_in_users_bookings`
  - `test_booking_and_cancellation_nonexistent_resources_return_404`
- **Seeding (`tests/test_seed.py`) — 1 passed**
  - `test_seed_initial_data_is_idempotent`

### Backend Coverage Breakdown

| Module | Statements | Missed | Coverage |
| --- | --- | --- | --- |
| `app/api/dependencies.py` | 29 | 2 | 93% |
| `app/api/routes/auth.py` | 20 | 0 | 100% |
| `app/api/routes/bookings.py` | 18 | 0 | 100% |
| `app/api/routes/events.py` | 38 | 0 | 100% |
| `app/core/config.py` | 16 | 0 | 100% |
| `app/core/database.py` | 23 | 9 | 61% |
| `app/core/datetime_utils.py` | 19 | 2 | 89% |
| `app/core/security.py` | 18 | 0 | 100% |
| `app/core/seed.py` | 18 | 0 | 100% |
| `app/main.py` | 22 | 1 | 95% |
| `app/models/*` | 48 | 0 | 100% |
| `app/repositories/*` | 82 | 0 | 100% |
| `app/schemas/*` | 91 | 3 | 97% |
| `app/services/*` | 118 | 0 | 100% |
| **TOTAL** | **560** | **17** | **97%** |

---

## Frontend Test Suite (`npm run test`)

### Passing Test Cases (6 / 6)

- `EventCard > enables Book button for upcoming event with seats`
- `EventCard > disables Book button when event is sold out`
- `EventCard > disables Book button when event has already started`
- `App authentication and dashboard flow > renders login view by default and switches to registration form`
- `App authentication and dashboard flow > logs in and displays upcoming events dashboard`
- `MyBookingsPage cancellation button rules > shows Cancel button only for upcoming confirmed bookings`
