import asyncio
import websockets
import json
import sys

async def test():
    try:
        async with websockets.connect('ws://127.0.0.1:8000/ws/scan') as ws:
            print("Connected!")
            await ws.send(json.dumps({'url':'https://example.com','mode':'bot','agents':[]}))
            print("Payload sent, waiting for messages...")
            while True:
                msg = await ws.recv()
                print(f"Received: {repr(msg)}")
    except websockets.exceptions.ConnectionClosed as e:
        print(f"Connection closed: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test())
