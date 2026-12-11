# TicketFlow — Event Ticket Booking System

A full-stack Event Ticket Booking System built using **Test-Driven Development (TDD)** with a **Python FastAPI + SQLite (SQLAlchemy)** REST API and a **React + TypeScript + Tailwind CSS** Single-Page Application (SPA).

---

## Overview & Key Features

### Backend REST API (FastAPI + SQLAlchemy + SQLite)
- **JWT Authentication & Role-Based Access Control (RBAC)**:
  - User registration (`POST /api/auth/register`) and login (`POST /api/auth/login`) with `bcrypt` password hashing and `PyJWT` Bearer tokens.
  - Public registration strictly creates `user` accounts (privilege escalation blocked).
  - Protected routes enforce valid JWT tokens; administrator routes enforce `admin` role (`403 Forbidden` for regular users).
- **Event Management (`POST/GET/PUT/DELETE /api/events`)**:
  - Unique case-insensitive `event_code` enforcement (`409 Conflict` on collisions).
  - Chronological upcoming events listing (`GET /api/events`), automatically excluding past events.
  - Multi-filter search (`GET /api/events/search`) supporting `name`, `venue`, `category`, date range (`start_date`, `end_date`), and price range (`min_price`, `max_price`).
- **Ticket Booking & Cancellation**:
  - Atomic seat reservation (`POST /api/events/:id/book`) enforcing whole integer ticket counts (`>= 1`), seat capacity limits, and past-event rejection.
  - Price snapshot stored on each booking (`total_price = ticket_price_at_booking * tickets`).
  - Admin seat replenishment (`POST /api/events/:id/add-seats`).
  - Personal booking history (`GET /api/bookings/me`) and owner-only, pre-event, single-use cancellation (`POST /api/bookings/:id/cancel`) that returns tickets to `seats_available`.

### Frontend SPA (React + TypeScript + Tailwind CSS)
- **Authentication Screen**: Clean Sign In / Create Account switch with validation and a one-click demo Admin credential helper.
- **Upcoming Events Dashboard**: Live event cards with category badges, event codes, seat availability alerts, multi-criteria search/filter bar, and disabled `Sold Out` / `Event Started` states.
- **Interactive Booking Modal**: Quantity selector with live total price calculation.
- **My Bookings Page**: Displays booking history with `confirmed` / `cancelled` status badges and a `Cancel` action only on cancellable reservations.
- **Admin Event Studio**: Create, edit, delete, and replenish seats (`+Seats`) for events.

---

## Project Structure

```text
ticket-booking/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routers & JWT/RBAC dependencies
│   │   ├── core/             # Config, SQLite engine, UTC helpers, security, seed
│   │   ├── models/           # SQLAlchemy ORM models (User, Event, Booking)
│   │   ├── repositories/     # Persistence & atomic seat update queries
│   │   ├── schemas/          # Pydantic request/response validation schemas
│   │   ├── services/         # Business logic (AuthService, EventService, BookingService)
│   │   └── main.py           # FastAPI application entrypoint
│   ├── tests/                # Pytest TDD test suite (97% coverage)
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/              # Typed HTTP API client
│   │   ├── components/       # Navbar, EventCard, EventSearchBar, BookingModal
│   │   ├── context/          # AuthContext (JWT persistence & session restore)
│   │   ├── pages/            # AuthPage, EventsDashboardPage, MyBookingsPage, AdminPage
│   │   ├── test/             # Vitest + React Testing Library specs
│   │   └── utils/            # Currency and date formatting helpers
│   ├── package.json
│   └── vite.config.ts
├── docs/screenshots/         # Application UI screenshots
├── prompts/                  # Raw exported AI conversation history
├── TEST_REPORT.md            # Detailed backend & frontend test report
└── README.md
```

---

## Local Setup & Running Instructions

### Prerequisites
- **Python 3.11+** (tested on Python 3.14.4)
- **Node.js 20+** and **npm** (tested on Node v24.18.0 / npm 11.16.0)

### 1. Backend Setup & Run

```bash
cd backend
python -m venv .venv

# Activate virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt

# Start the FastAPI server (auto-creates ticket_booking.db and seeds demo admin + starter events)
uvicorn app.main:app --reload --port 8000
```

- API runs at: `http://127.0.0.1:8000`
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`
- Default seeded Admin credentials (for local evaluation):
  - **Email**: `admin@ticketflow.dev`
  - **Password**: `Admin@12345`

### 2. Frontend Setup & Run

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

- Frontend SPA runs at: `http://localhost:5173` (Vite proxies `/api/*` requests to `http://127.0.0.1:8000`).

---

## Running the Test Suites

### Backend Tests (`pytest` + coverage)
```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -vv --cov=app --cov-report=term-missing
```
Result: **27 passed** (`97%` statement coverage). See [TEST_REPORT.md](TEST_REPORT.md) for full details.

### Frontend Tests (`vitest`) & Build
```bash
cd frontend
npm run build
npm test
```
Result: **6 passed**, production TypeScript + Vite build clean.

---

## Screenshots

### Sign In & Registration
![Sign In Page](docs/screenshots/login.png)

### Upcoming Events Dashboard & Search Filters
![Upcoming Events Dashboard](docs/screenshots/dashboard.png)

### My Bookings & Cancellation
![My Bookings Page](docs/screenshots/bookings.png)

### Admin Event Studio
![Admin Event Studio](docs/screenshots/admin.png)

---

## My AI Usage

### AI Tools Used
- **Google Antigravity (Gemini)**: Used as an AI pair-programming and agentic engineering assistant across the entire development lifecycle.

### How I Used AI
1. **Architecture & SOLID Design**: Used Antigravity to structure the FastAPI backend into clean `models`, `schemas`, `repositories`, `services`, and `api/routes` layers so business logic remained decoupled from HTTP transport and persistence details.
2. **TDD Red-Green-Refactor Workflow**: Collaborated with the AI to write failing `pytest` specifications first for each slice (`test_auth.py`, `test_events.py`, `test_bookings.py`), confirm `RED` failures, implement minimal `GREEN` logic (including atomic SQL seat decrements and a `UTCDateTime` SQLite `TypeDecorator`), and refactor shared validations (`_ensure_unique_event_code`). Every commit authored with AI assistance carries a `Co-authored-by` trailer.
3. **Debugging Environment Issues**: Used AI diagnostics (`faulthandler` stack traces) when `pytest` stalled during `TestClient` startup on Windows, pinpointing Python `asyncio.ProactorEventLoop._make_self_pipe()` blocking inside a sandboxed loopback socket environment.
4. **Frontend UI & Verification**: Used the AI to scaffold the React + TypeScript + Tailwind CSS v4 SPA, write Vitest + React Testing Library unit tests, and run an automated browser verification pass across login, filtering, booking, cancellation, and admin views.

### Reflection on AI Impact
Using AI accelerated boilerplate setup (Pydantic schemas, SQLAlchemy repositories, Tailwind UI layout) while keeping discipline around strict Red-Green-Refactor TDD. Rather than blindly accepting generated code, verifying every backend rule with isolated file-backed SQLite tests and checking rendered browser screenshots caught subtle edge cases early (such as SQLite naive/aware datetime comparisons, `SessionLocal` context lifecycle in `conftest.py`, and responsive navbar wrapping on narrow mobile viewports).

---

## Prompt History

Unedited raw AI session transcript exported directly in [`prompts/antigravity-session.jsonl`](prompts/antigravity-session.jsonl).
