import requests
import json
from pathlib import Path

URL = "https://hydrogen.realisticbwr.org/api/public/servers"
SERVER_OUTPUT_PATH = Path(__file__).with_name("serveroutput.json")
LINKED_ACCOUNT_PATH = Path(__file__).with_name("linked_account.json")
ROBLOX_USERNAMES_URL = "https://users.roblox.com/v1/usernames/users"
ROBLOX_PRESENCE_URL = "https://presence.roblox.com/v1/presence/users"


def _request_json(method, url, *, payload=None, timeout=10):
    try:
        response = requests.request(method, url, json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}
    except ValueError as error:
        return {"error": str(error)}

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


def resolve_roblox_username(username):
    cleaned = username.strip().lstrip("@")
    if not cleaned:
        return {"error": "Enter a Roblox username."}
    if len(cleaned) > 50:
        return {"error": "Roblox usernames cannot exceed 50 characters."}

    response = _request_json(
        "POST",
        ROBLOX_USERNAMES_URL,
        payload={"usernames": [cleaned], "excludeBannedUsers": False},
    )
    if response.get("error"):
        return response

    matches = response.get("data") or []
    if not matches:
        return {"error": f"No Roblox user found named '{cleaned}'."}
    user = matches[0]
    user_id = user.get("id")
    if not user_id:
        return {"error": "The Roblox user lookup did not return a user ID."}
    return {
        "robloxId": str(user_id),
        "robloxUsername": user.get("name") or cleaned,
        "robloxDisplayName": user.get("displayName") or user.get("name") or cleaned,
    }


def fetch_roblox_presence(roblox_id):
    try:
        user_ids = [int(roblox_id)]
    except (TypeError, ValueError):
        return {"error": "The linked Roblox account has an invalid user ID."}

    response = _request_json(
        "POST",
        ROBLOX_PRESENCE_URL,
        payload={"userIds": user_ids},
    )
    if response.get("error"):
        return response

    presences = response.get("userPresences") or []
    if not presences:
        return {"error": "Roblox did not return a presence for this account."}
    return presences[0]


def save_linked_account(account):
    try:
        with LINKED_ACCOUNT_PATH.open("w", encoding="utf-8") as output_file:
            json.dump(account, output_file, indent=4)
        return account
    except (OSError, TypeError) as error:
        return {"error": str(error)}


def load_linked_account():
    try:
        with LINKED_ACCOUNT_PATH.open(encoding="utf-8") as input_file:
            account = json.load(input_file)
        return account if isinstance(account, dict) else {"error": "Linked account data is invalid."}
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as error:
        return {"error": str(error)}


def unlink_account():
    try:
        LINKED_ACCOUNT_PATH.unlink(missing_ok=True)
        return {}
    except OSError as error:
        return {"error": str(error)}


if __name__ == "__main__":
    update_serveroutputfile()