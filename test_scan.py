import urllib.request
import json
import time

def test_scan():
    url = "http://127.0.0.1:8000/scan"
    data = json.dumps({"url": "yogelectroprocess.com"}).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    
    req = urllib.request.Request(url, data=data, headers=headers)
    
    print("Testing scan endpoint...")
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                print("Scan successful!")
                print(response.read().decode('utf-8'))
            else:
                print(f"Scan failed with status {response.status}")
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} {e.reason}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    time.sleep(2)
    test_scan()
