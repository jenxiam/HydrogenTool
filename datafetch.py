import requests 
import json 
import time

url = "https://hydrogen.realisticbwr.org/api/public/servers"

while True:
    try:
        data = requests.get(url).json()

        servers = data["data"]["servers"]

        for server in servers:
            state = server.get("privateServerData", {})
            print(f"Demand: {state.get('Unit1', {}).get('Demand')}")

    except Exception as e:
        print("Error:", e)

    time.sleep(5)

with open ()