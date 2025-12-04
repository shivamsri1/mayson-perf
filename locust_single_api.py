# locust_single_api.py
from locust import HttpUser, task
import json

# Load all API definitions from config/apis.json
with open("config/apis.json") as f:
    APIS = json.load(f)

# Optional payloads for APIs (mostly used by POST/PUT requests)
with open("data/payload_signup.json") as f:
    PAYLOADS = json.load(f)

# Choose which API to run here
# Examples: "signup", "login", "workspace_list"
API_TO_TEST = "workspace_list"  # Change to any API name in apis.json

class SingleAPITest(HttpUser):
    @task
    def run_selected_api(self):
        api = APIS.get(API_TO_TEST)
        if not api:
            print(f"API '{API_TO_TEST}' not found in config/apis.json")
            return

        method = api["method"]
        endpoint = api["endpoint"]

        print(f"Running {API_TO_TEST} -> {method} {endpoint}")

        payload = PAYLOADS.get(API_TO_TEST)

        if method.upper() == "POST":
            self.client.post(endpoint, json=payload)
        elif method.upper() == "PUT":
            self.client.put(endpoint, json=payload)
        elif method.upper() == "GET":
            # For future GET payload support, we can map to query params here.
            self.client.get(endpoint)
