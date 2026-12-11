from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.core.security import create_access_token, hash_password
from app.models.user import User


def _iso_offset(days: int = 0, hours: int = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days, hours=hours)).isoformat()


def _create_event(client: TestClient, admin_headers: dict[str, str], **overrides) -> dict:
    payload = {
        "event_code": "BK-EVT-01",
        "name": "Tech Innovation Summit",
        "venue": "Apex Convention Hall",
        "category": "conference",
        "date_time": _iso_offset(days=7),
        "ticket_price": 45.5,
        "seats_available": 20,
    }
    payload.update(overrides)
    response = client.post("/api/events", json=payload, headers=admin_headers)
    assert response.status_code == 201
    return response.json()


class TestBookingsEndpoints:
    """TDD test suite for ticket booking, seat replenishment, and cancellation."""

    def test_bookings_endpoints_require_authentication(self, client: TestClient) -> None:
        assert client.post("/api/events/1/book", json={"tickets": 1}).status_code == 401
        assert client.post("/api/events/1/add-seats", json={"seats": 10}).status_code == 401
        assert client.get("/api/bookings/me").status_code == 401
        assert client.post("/api/bookings/1/cancel").status_code == 401

    def test_book_tickets_successfully_and_preserve_booking_price(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, ticket_price=45.5, seats_available=20)

        book_res = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 3},
            headers=user_headers,
        )
        assert book_res.status_code == 201
        booking = book_res.json()
        assert booking["event_id"] == event["id"]
        assert booking["tickets"] == 3
        assert booking["total_price"] == 136.5
        assert booking["status"] == "confirmed"
        assert booking["booked_at"]

        # Seats available decreased by 3
        events = client.get("/api/events", headers=user_headers).json()
        assert events[0]["seats_available"] == 17

        # Even if admin changes ticket_price later, existing booking keeps price at booking time
        client.put(
            f"/api/events/{event['id']}",
            json={"ticket_price": 90.0},
            headers=admin_headers,
        )
        my_bookings = client.get("/api/bookings/me", headers=user_headers).json()
        assert len(my_bookings) == 1
        assert my_bookings[0]["total_price"] == 136.5

    def test_book_invalid_ticket_counts_rejected_without_changing_seats(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, seats_available=5)

        for invalid_payload in [{"tickets": 0}, {"tickets": -2}, {"tickets": 1.5}, {"tickets": True}]:
            res = client.post(
                f"/api/events/{event['id']}/book",
                json=invalid_payload,
                headers=user_headers,
            )
            assert res.status_code == 422

        too_many = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 6},
            headers=user_headers,
        )
        assert too_many.status_code == 400
        assert "seats" in too_many.json()["detail"].lower()

        events = client.get("/api/events", headers=user_headers).json()
        assert events[0]["seats_available"] == 5

    def test_cannot_book_past_event(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        past_event = _create_event(
            client,
            admin_headers,
            event_code="PAST-BK",
            date_time=_iso_offset(days=-1),
            seats_available=10,
        )

        res = client.post(
            f"/api/events/{past_event['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        )
        assert res.status_code == 400
        assert "past" in res.json()["detail"].lower() or "started" in res.json()["detail"].lower()

    def test_admin_adds_seats_and_regular_user_forbidden(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, seats_available=10)

        forbidden = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 25},
            headers=user_headers,
        )
        assert forbidden.status_code == 403

        bad_qty = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 0},
            headers=admin_headers,
        )
        assert bad_qty.status_code == 422

        added = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 50},
            headers=admin_headers,
        )
        assert added.status_code == 200
        assert added.json()["seats_available"] == 60

    def test_cancel_booking_restores_seats_and_rejects_double_cancel(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, seats_available=10)
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 4},
            headers=user_headers,
        ).json()

        cancel_res = client.post(
            f"/api/bookings/{booking['id']}/cancel", headers=user_headers
        )
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "cancelled"

        # Seats returned to event
        events = client.get("/api/events", headers=user_headers).json()
        assert events[0]["seats_available"] == 10

        # Cannot cancel twice
        second_cancel = client.post(
            f"/api/bookings/{booking['id']}/cancel", headers=user_headers
        )
        assert second_cancel.status_code == 400
        assert "already cancelled" in second_cancel.json()["detail"].lower()

    def test_only_booking_owner_can_cancel_and_only_before_event_starts(
        self,
        client: TestClient,
        db_session,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        other_user = User(
            name="Other User",
            email="other@example.com",
            hashed_password=hash_password("Password123!"),
            role="user",
        )
        db_session.add(other_user)
        db_session.commit()
        db_session.refresh(other_user)
        other_headers = {
            "Authorization": f"Bearer {create_access_token(str(other_user.id), other_user.role)}"
        }

        event = _create_event(client, admin_headers, seats_available=10)
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        ).json()

        # Other user and even admin cannot cancel another user's booking
        assert (
            client.post(
                f"/api/bookings/{booking['id']}/cancel", headers=other_headers
            ).status_code
            == 403
        )
        assert (
            client.post(
                f"/api/bookings/{booking['id']}/cancel", headers=admin_headers
            ).status_code
            == 403
        )

        # Simulate event having already started -> owner cannot cancel
        client.put(
            f"/api/events/{event['id']}",
            json={"date_time": _iso_offset(hours=-1)},
            headers=admin_headers,
        )
        late_cancel = client.post(
            f"/api/bookings/{booking['id']}/cancel", headers=user_headers
        )
        assert late_cancel.status_code == 400

    def test_my_bookings_only_returns_logged_in_users_bookings(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, seats_available=20)
        client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers)
        client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=admin_headers)

        user_bookings = client.get("/api/bookings/me", headers=user_headers).json()
        admin_bookings = client.get("/api/bookings/me", headers=admin_headers).json()

        assert len(user_bookings) == 1
        assert user_bookings[0]["tickets"] == 2
        assert user_bookings[0]["event"]["event_code"] == "BK-EVT-01"
        assert len(admin_bookings) == 1
        assert admin_bookings[0]["tickets"] == 1

    def test_booking_and_cancellation_nonexistent_resources_return_404(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        assert (
            client.post("/api/events/99999/book", json={"tickets": 1}, headers=user_headers).status_code
            == 404
        )
        assert (
            client.post(
                "/api/events/99999/add-seats", json={"seats": 10}, headers=admin_headers
            ).status_code
            == 404
        )
        assert (
            client.post("/api/bookings/99999/cancel", headers=user_headers).status_code == 404
        )
