from app import app, events, Event, next_id
import pytest

@pytest.fixture(autouse=True)
def reset_data():
    """Reset the in-memory database before each test"""
    # Clear events list
    events.clear()
    # Reset to initial state
    events.append(Event(1, "Tech Meetup"))
    events.append(Event(2, "Python Workshop"))
    # Reset ID counter
    next_id[0] = 3
    yield
    # Cleanup after test (optional)


def test_welcome_route():
    """Test the welcome message endpoint"""
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data


def test_get_events():
    """Test retrieving all events"""
    client = app.test_client()
    response = client.get("/events")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["title"] == "Tech Meetup"


def test_create_event():
    """Test creating a new event with POST"""
    client = app.test_client()
    response = client.post("/events", json={"title": "Hackathon"})
    assert response.status_code == 201
    data = response.get_json()
    assert "id" in data
    assert data["title"] == "Hackathon"
    assert data["id"] == 3  # Should be next ID


def test_create_event_missing_title():
    """Test that creating an event without title returns 400"""
    client = app.test_client()
    response = client.post("/events", json={})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_update_event():
    """Test updating an existing event with PATCH"""
    client = app.test_client()
    response = client.patch("/events/1", json={"title": "Hackathon 2025"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Hackathon 2025"
    assert data["id"] == 1


def test_update_event_not_found():
    """Test that updating a non-existent event returns 404"""
    client = app.test_client()
    response = client.patch("/events/99", json={"title": "Ghost Event"})
    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data


def test_update_event_missing_title():
    """Test that updating without title returns 400"""
    client = app.test_client()
    response = client.patch("/events/1", json={})
    assert response.status_code == 400


def test_delete_event():
    """Test deleting an event with DELETE"""
    client = app.test_client()
    response = client.delete("/events/2")
    assert response.status_code == 204
    # Verify no content in response
    assert response.data == b''
    
    # Verify event was actually deleted
    get_response = client.get("/events")
    data = get_response.get_json()
    assert len(data) == 1
    assert all(event["id"] != 2 for event in data)


def test_delete_event_not_found():
    """Test that deleting a non-existent event returns 404"""
    client = app.test_client()
    response = client.delete("/events/99")
    assert response.status_code == 404


def test_crud_workflow():
    """Test a complete CRUD workflow"""
    client = app.test_client()
    
    # CREATE
    create_response = client.post("/events", json={"title": "New Event"})
    assert create_response.status_code == 201
    event_id = create_response.get_json()["id"]
    
    # READ
    get_response = client.get("/events")
    assert get_response.status_code == 200
    events_list = get_response.get_json()
    assert any(e["id"] == event_id for e in events_list)
    
    # UPDATE
    update_response = client.patch(f"/events/{event_id}", json={"title": "Updated Event"})
    assert update_response.status_code == 200
    assert update_response.get_json()["title"] == "Updated Event"
    
    # DELETE
    delete_response = client.delete(f"/events/{event_id}")
    assert delete_response.status_code == 204
    
    # VERIFY DELETION
    final_response = client.get("/events")
    final_events = final_response.get_json()
    assert not any(e["id"] == event_id for e in final_events)