import pytest
import time
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_websocket_connect_valid(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        data = websocket.receive_json()
        assert data["type"] == "system"
        assert "joined" in data["message"]

def test_websocket_reject_no_username(client):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python") as websocket:
            pass

def test_websocket_send_message(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        # Receive join message
        join_msg = websocket.receive_json()
        assert join_msg["type"] == "system"
        
        # Send message
        websocket.send_json({"type": "message", "text": "Hello!"})
        
        # Receive response (skip any system messages)
        response = None
        while response is None:
            data = websocket.receive_json()
            if data["type"] == "message":
                response = data
        
        assert response["type"] == "message"
        assert response["text"] == "Hello!"
        assert response["username"] == "alice"

def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/shared?username=alice") as ws1:
        # Receive join message for alice
        msg1 = ws1.receive_json()
        assert msg1["type"] == "system"
        
        with client.websocket_connect("/ws/rooms/shared?username=bob") as ws2:
            # Receive join message for bob
            msg2 = ws2.receive_json()
            assert msg2["type"] == "system"
            
            time.sleep(0.1)
            
            # Send message from alice
            ws1.send_json({"type": "message", "text": "Hello from Alice"})
            
            # Collect messages from both clients (skip system messages)
            responses = []
            for ws in [ws1, ws2]:
                while True:
                    data = ws.receive_json()
                    if data["type"] == "message":
                        responses.append(data)
                        break
            
            # Check both received the message
            assert len(responses) == 2
            for response in responses:
                assert response["type"] == "message"
                assert response["text"] == "Hello from Alice"
                assert response["username"] == "alice"

def test_different_rooms(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        # Receive join message
        ws1.receive_json()
        
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()
            
            # Send message in room1
            ws1.send_json({"type": "message", "text": "Secret message"})
            
            # ws1 receives its own message
            response1 = None
            while response1 is None:
                data = ws1.receive_json()
                if data["type"] == "message":
                    response1 = data
            
            assert response1["text"] == "Secret message"
            
            # Wait a bit to ensure no message arrives to ws2
            time.sleep(0.3)
            
            # Verify room users via HTTP
            response = client.get("/rooms/room1/users")
            assert response.json()["users"] == ["alice"]
            
            response = client.get("/rooms/room2/users")
            assert response.json()["users"] == ["bob"]

def test_message_too_long(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        # Receive join message
        websocket.receive_json()
        
        long_text = "x" * 301
        websocket.send_json({"type": "message", "text": long_text})
        
        error_response = websocket.receive_json()
        assert error_response["type"] == "error"
        assert "too long" in error_response["detail"]

def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/testroom?username=alice") as websocket:
        # Receive join message
        websocket.receive_json()
        
        response = client.get("/rooms/testroom/users")
        assert response.json()["users"] == ["alice"]
    
    # After disconnect
    time.sleep(0.1)
    response = client.get("/rooms/testroom/users")
    assert response.json()["users"] == []