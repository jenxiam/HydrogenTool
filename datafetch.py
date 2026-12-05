import requests
import json
import time

URL = "https://hydrogen.realisticbwr.org/api/public/servers"

def fetch_data():
    try:
        response = requests.get(URL, timeout=10).json()
        return response
    except Exception as e:
        return {"error": str(e)}
    time.sleep(25)  

def update_serveroutputfile():
    data = fetch_data()
    with open("serveroutput.json", "w") as f:
        json.dump(data, f, indent=4)


if __name__ == "__main__":
    fetch_data()
    update_serveroutputfile()