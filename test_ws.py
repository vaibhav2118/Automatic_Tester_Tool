import asyncio
import websockets
import json
import urllib.request

async def test_websocket():
    # Check HTTP first
    try:
        print("Checking HTTP /api/status...")
        with urllib.request.urlopen("http://127.0.0.1:8000/api/status") as response:
            print(f"HTTP Status: {response.getcode()}")
            print(response.read().decode())
    except Exception as e:
        print(f"HTTP check failed: {e}")

    uri = "ws://127.0.0.1:8000/ws/scan"
    print(f"Connecting to {uri}...")
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected!")
            
            # Send start message
            msg = json.dumps({"url": "yogelectroprocess.com"})
            await websocket.send(msg)
            print(f"Sent: {msg}")
            
            # Receive messages
            while True:
                response = await websocket.recv()
                data = json.loads(response)
                print(f"Received: {data}")
                if data.get("type") == "complete" or data.get("type") == "error":
                    break
            
            print("Test passed!")
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())
