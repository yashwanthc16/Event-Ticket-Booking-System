from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


def _iso_offset(days: int, hours: int = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days, hours=hours)).isoformat()


def _sample_event_payload(**overrides) -> dict:
    payload = {
        "event_code": "CON-2026-01",
        "name": "Symphony Under the Stars",
        "venue": "Grand Amphitheatre",
        "category": "concert",
        "date_time": _iso_offset(days=10),
        "ticket_price": 75.0,
        "seats_available": 150,
    }
    payload.update(overrides)
    return payload


class TestEventsEndpoints:
    """TDD test suite for event management, listing, and search."""

    def test_events_endpoints_require_authentication(self, client: TestClient) -> None:
        assert client.get("/api/events").status_code == 401
        assert client.get("/api/events/search").status_code == 401
        assert client.post("/api/events", json=_sample_event_payload()).status_code == 401
        assert client.put("/api/events/1", json={"name": "Updated"}).status_code == 401
        assert client.delete("/api/events/1").status_code == 401

    def test_regular_user_cannot_create_update_or_delete_events(
        self, client: TestClient, user_headers: dict[str, str], admin_headers: dict[str, str]
    ) -> None:
        create_res = client.post(
            "/api/events", json=_sample_event_payload(), headers=user_headers
        )
        assert create_res.status_code == 403

        admin_res = client.post(
            "/api/events", json=_sample_event_payload(), headers=admin_headers
        )
        event_id = admin_res.json()["id"]

        update_res = client.put(
            f"/api/events/{event_id}", json={"name": "Hack"}, headers=user_headers
        )
        assert update_res.status_code == 403

        delete_res = client.delete(f"/api/events/{event_id}", headers=user_headers)
        assert delete_res.status_code == 403

    def test_admin_creates_event_successfully(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        payload = _sample_event_payload()
        response = client.post("/api/events", json=payload, headers=admin_headers)

        assert response.status_code == 201
        data = response.json()
        assert isinstance(data["id"], int)
        assert data["event_code"] == "CON-2026-01"
        assert data["name"] == "Symphony Under the Stars"
        assert data["venue"] == "Grand Amphitheatre"
        assert data["category"] == "concert"
        assert data["ticket_price"] == 75.0
        assert data["seats_available"] == 150

    def test_duplicate_event_code_rejected_on_create(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        first = client.post(
            "/api/events", json=_sample_event_payload(event_code="EVT-DUP"), headers=admin_headers
        )
        assert first.status_code == 201

        duplicate = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="evt-dup", name="Another Event"),
            headers=admin_headers,
        )
        assert duplicate.status_code == 409
        assert "event code" in duplicate.json()["detail"].lower()

    def test_create_event_invalid_fields_rejected(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        bad_price = client.post(
            "/api/events",
            json=_sample_event_payload(ticket_price=-10),
            headers=admin_headers,
        )
        assert bad_price.status_code == 422

        bad_seats = client.post(
            "/api/events",
            json=_sample_event_payload(seats_available=-1),
            headers=admin_headers,
        )
        assert bad_seats.status_code == 422

    def test_list_upcoming_events_excludes_past_and_sorts_chronologically(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="PAST-01",
                name="Past Gala",
                date_time=_iso_offset(days=-2),
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="FUT-20",
                name="Later Expo",
                date_time=_iso_offset(days=20),
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="FUT-05",
                name="Sooner Show",
                date_time=_iso_offset(days=5),
            ),
            headers=admin_headers,
        )

        response = client.get("/api/events", headers=user_headers)
        assert response.status_code == 200
        items = response.json()
        assert [item["event_code"] for item in items] == ["FUT-05", "FUT-20"]

    def test_search_events_by_name_venue_category_date_and_price(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        events = [
            _sample_event_payload(
                event_code="CON-1",
                name="Rock Fest Live",
                venue="Metro Arena",
                category="concert",
                date_time=_iso_offset(days=5),
                ticket_price=50.0,
            ),
            _sample_event_payload(
                event_code="CONF-1",
                name="AI Summit 2026",
                venue="Tech Convention Center",
                category="conference",
                date_time=_iso_offset(days=15),
                ticket_price=200.0,
            ),
            _sample_event_payload(
                event_code="SPT-1",
                name="City Derby Cup",
                venue="Metro Stadium",
                category="sports",
                date_time=_iso_offset(days=25),
                ticket_price=120.0,
            ),
            _sample_event_payload(
                event_code="OLD-1",
                name="Rock Past",
                venue="Metro Arena",
                category="concert",
                date_time=_iso_offset(days=-3),
                ticket_price=40.0,
            ),
        ]
        for ev in events:
            assert client.post("/api/events", json=ev, headers=admin_headers).status_code == 201

        by_name = client.get("/api/events/search?name=rock", headers=user_headers)
        assert [e["event_code"] for e in by_name.json()] == ["CON-1"]

        by_venue = client.get("/api/events/search?venue=metro", headers=user_headers)
        assert [e["event_code"] for e in by_venue.json()] == ["CON-1", "SPT-1"]

        by_cat = client.get("/api/events/search?category=CONFERENCE", headers=user_headers)
        assert [e["event_code"] for e in by_cat.json()] == ["CONF-1"]

        by_price = client.get(
            "/api/events/search?min_price=60&max_price=150", headers=user_headers
        )
        assert [e["event_code"] for e in by_price.json()] == ["SPT-1"]

        start = _iso_offset(days=10)
        end = _iso_offset(days=20)
        by_date = client.get(
            "/api/events/search",
            params={"start_date": start, "end_date": end},
            headers=user_headers,
        )
        assert [e["event_code"] for e in by_date.json()] == ["CONF-1"]

    def test_update_event_and_unique_code_enforcement(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        e1 = client.post(
            "/api/events", json=_sample_event_payload(event_code="EV-1"), headers=admin_headers
        ).json()
        e2 = client.post(
            "/api/events", json=_sample_event_payload(event_code="EV-2"), headers=admin_headers
        ).json()

        # Updating own details while keeping own event_code succeeds
        same_code = client.put(
            f"/api/events/{e1['id']}",
            json={"event_code": "EV-1", "name": "Updated Concert", "ticket_price": 99.5},
            headers=admin_headers,
        )
        assert same_code.status_code == 200
        assert same_code.json()["name"] == "Updated Concert"
        assert same_code.json()["ticket_price"] == 99.5

        # Colliding with another event's code fails with 409
        conflict = client.put(
            f"/api/events/{e1['id']}",
            json={"event_code": "EV-2"},
            headers=admin_headers,
        )
        assert conflict.status_code == 409

        # Non-existent event returns 404
        missing = client.put(
            "/api/events/99999",
            json={"name": "Ghost"},
            headers=admin_headers,
        )
        assert missing.status_code == 404

    def test_delete_event(
        self, client: TestClient, admin_headers: dict[str, str], user_headers: dict[str, str]
    ) -> None:
        created = client.post(
            "/api/events", json=_sample_event_payload(event_code="DEL-1"), headers=admin_headers
        ).json()

        delete_res = client.delete(f"/api/events/{created['id']}", headers=admin_headers)
        assert delete_res.status_code == 200

        listing = client.get("/api/events", headers=user_headers).json()
        assert all(item["id"] != created["id"] for item in listing)

        missing = client.delete(f"/api/events/{created['id']}", headers=admin_headers)
        assert missing.status_code == 404
