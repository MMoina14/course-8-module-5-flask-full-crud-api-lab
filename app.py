from flask import Flask, jsonify, request

app = Flask(__name__)

# Simulated data
class Event:
    def __init__(self, id, title):
        self.id = id
        self.title = title

    def to_dict(self):
        return {"id": self.id, "title": self.title}

events = [
    Event(1, "Tech Meetup"),
    Event(2, "Python Workshop")
]

# Counter for generating new event IDs (using list so tests can modify it)
next_id = [3]


# Welcome route
@app.route('/', methods=['GET'])
def welcome():
    """Return a welcome message"""
    return jsonify({"message": "Welcome to the Event Management API"})


# GET /events - Retrieve all events
@app.route('/events', methods=['GET'])
def get_events():
    """Return all events as JSON"""
    return jsonify([event.to_dict() for event in events])


# POST /events - Create a new event from JSON input
@app.route('/events', methods=['POST'])
def create_event():
    """
    Create a new event from JSON data in request body.
    Expected format: {"title": "Event Title"}
    Returns: 201 Created with the new event data
    """
    # Get JSON data from request
    data = request.get_json()
    
    # Validate that title is provided
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    
    # Create new event
    new_event = Event(next_id[0], data['title'])
    events.append(new_event)
    next_id[0] += 1
    
    # Return 201 Created with the new event
    return jsonify(new_event.to_dict()), 201


# PATCH /events/<id> - Update the title of an event
@app.route('/events/<int:id>', methods=['PATCH'])
def update_event(id):
    """
    Update an existing event's title.
    Expected format: {"title": "Updated Title"}
    Returns: 200 OK with updated event or 404 if not found
    """
    # Get JSON data from request
    data = request.get_json()
    
    # Validate that title is provided
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400
    
    # Find the event by ID
    for event in events:
        if event.id == id:
            # Update the title
            event.title = data['title']
            return jsonify(event.to_dict()), 200
    
    # Event not found
    return jsonify({"error": "Event not found"}), 404


# DELETE /events/<id> - Remove an event from the list
@app.route('/events/<int:id>', methods=['DELETE'])
def delete_event(id):
    """
    Delete an event by ID.
    Returns: 204 No Content on success or 404 if not found
    """
    global events
    
    # Find and remove the event
    for i, event in enumerate(events):
        if event.id == id:
            events.pop(i)
            # Return 204 No Content (no response body)
            return '', 204
    
    # Event not found
    return jsonify({"error": "Event not found"}), 404


if __name__ == "__main__":
    app.run(debug=True)