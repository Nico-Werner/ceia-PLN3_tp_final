import requests
import json

# First, login to get a token
login_url = "http://localhost:8000/auth/login"
login_payload = {
    "username": "admin",
    "password": "admin123"  # From auth.py
}

print("Logging in...")
login_response = requests.post(login_url, data=login_payload)
if login_response.status_code != 200:
    print(f"Login failed: {login_response.status_code} - {login_response.text}")
    exit(1)

token_data = login_response.json()
access_token = token_data["access_token"]
print(f"Login successful, got token: {access_token[:20]}...")

# Now test the pipeline endpoint
url = "http://localhost:8000/pipeline/process-transaction"

# Corrected request body based on TransactionData model
payload = {
    "transaction_data": {
        "id": "TXN-2025-001",
        "amount": 15000,
        "merchant": "Electronics Store",
        "location": "International - Nigeria",
        "time": "10:30",  # Changed from timestamp to time in HH:MM format
        "user_id": "USER_123",  # Changed from metadata to user_id
        "user_behavior": "first_time_international"
    },
    "include_vision_analysis": False,
    "image_path": None
}

# Set up authentication with the token
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {access_token}"
}

print("\nMaking pipeline request to:", url)
print("Payload:", json.dumps(payload, indent=2))

try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        print("Response:", json.dumps(response.json(), indent=2))
    else:
        print("Error Response:", response.text)
except Exception as e:
    print(f"Error: {e}")