import requests
import json
from pathlib import Path

URL = "https://hydrogen.realisticbwr.org/api/public/servers"
SERVER_OUTPUT_PATH = Path(__file__).with_name("serveroutput.json")

def fetch_data():
    try:
        response = requests.get(URL, timeout=10).json()
        return response
    except Exception as e:
        return {"error": str(e)}  

def update_serveroutputfile():
    data = fetch_data()
    if data.get("error"):
        return data
    try:
        with SERVER_OUTPUT_PATH.open("w", encoding="utf-8") as output_file:
            json.dump(data, output_file, indent=4)
    except OSError as error:
        return {"error": str(error)}
    return data


def load_serveroutputfile():
    try:
        with SERVER_OUTPUT_PATH.open(encoding="utf-8") as input_file:
            return json.load(input_file)
    except (OSError, json.JSONDecodeError) as error:
        return {"error": str(error)}


if __name__ == "__main__":
    update_serveroutputfile()