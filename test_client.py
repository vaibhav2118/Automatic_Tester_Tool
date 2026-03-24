import asyncio
import websockets
import json

async def test():
    with open('ws_output.txt', 'w', encoding='utf-8') as f:
        try:
            async with websockets.connect('ws://127.0.0.1:8000/ws/scan') as ws:
                f.write("Connected!\n")
                await ws.send(json.dumps({'url':'https://example.com','mode':'bot','agents':[]}))
                f.write("Payload sent...\n")
                while True:
                    msg = await ws.recv()
                    f.write(f"Received: {msg}\n")
        except Exception as e:
            f.write(f"Exception: {e}\n")

if __name__ == "__main__":
    asyncio.run(test())
