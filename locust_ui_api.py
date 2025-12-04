from locust import HttpUser, task, between
from locust.exception import StopUser
import json

# Load login API definition and payload once on import
with open("config/apis.json") as api_file:
    APIS = json.load(api_file)

with open("data/payload_signup.json") as payload_file:
    PAYLOADS = json.load(payload_file)

LOGIN_API = APIS.get("login", {})
LOGIN_PAYLOAD = PAYLOADS.get("login", {})
WORKSPACE_API = APIS.get("workspace_list", {})


class LoginHappyFlowUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def login(self):
        method = LOGIN_API.get("method", "POST").upper()
        endpoint = LOGIN_API.get("endpoint")

        if not endpoint:
            self.environment.events.request_failure.fire(
                request_type=method,
                name="login",
                response_time=0,
                response_length=0,
                exception=ValueError("Login endpoint missing in config/apis.json"),
            )
            return

        if method != "POST":
            self.environment.events.request_failure.fire(
                request_type=method,
                name="login",
                response_time=0,
                response_length=0,
                exception=ValueError("Login happy path expects POST method"),
            )
            return

        payload = LOGIN_PAYLOAD or {}
        with self.client.post(
            endpoint,
            json=payload,
            name="login",
            catch_response=True,
        ) as response:
            if response.status_code >= 400:
                response.failure(f"Login happy path failed: {response.text}")
                # If this is the first failure in the whole test run, log it clearly
                if self.environment.stats.total.num_failures == 1:
                    print("[ALERT] First load failed in LoginHappyFlowUser")
                # Optionally stop this user after first failed load
                raise StopUser()
                return

            # Try to extract and store token from the login response
            try:
                data = response.json()
            except ValueError:
                # Not JSON, treat as success but we can't extract a token
                return

            # Adjust these keys to match your API response structure
            # API returns tokens under "value"
            value = data.get("value", {})
            token = (
                value.get("access_token")
                or data.get("access_token")
                or data.get("token")
            )

            if token:
                # Store on the user so it can be reused by other tasks
                self.token = token
                # Optionally log once for debugging
                print(f"[LoginHappyFlowUser] Got token: {token[:20]}...")


class LoginAndWorkspaceUser(HttpUser):
    """
    Flow:
      - on_start: login and store token
      - task: call workspace_list with Authorization header
    """
    wait_time = between(1, 2)

    def on_start(self):
        # Login once when the user is created
        method = LOGIN_API.get("method", "POST").upper()
        endpoint = LOGIN_API.get("endpoint")
        payload = LOGIN_PAYLOAD or {}

        if not endpoint or method != "POST":
            return

        with self.client.post(
            endpoint,
            json=payload,
            name="login",
            catch_response=True,
        ) as response:
            if response.status_code >= 400:
                response.failure(f"Login failed: {response.text}")
                if self.environment.stats.total.num_failures == 1:
                    print("[ALERT] First load failed in LoginAndWorkspaceUser login")
                # Do not stop the user here; let Locust record the failure and continue
                return

            try:
                data = response.json()
            except ValueError:
                return

            # Debug: inspect full login payload shape once
            print(f"[LoginAndWorkspaceUser] Login response JSON: {data}")

            # API returns tokens under "value"
            value = data.get("value", {})
            token = (
                value.get("access_token")
                or data.get("access_token")
                or data.get("token")
            )

            if token:
                self.token = token
                print(f"[LoginAndWorkspaceUser] Got token: {token[:20]}...")

    @task
    def workspace_list(self):
        endpoint = WORKSPACE_API.get("endpoint")
        if not endpoint:
            return

        headers = {}
        token = getattr(self, "token", None)
        if token:
            headers["Authorization"] = f"Bearer {token}"

        with self.client.get(
            endpoint,
            headers=headers,
            name="workspace_list",
            catch_response=True,
        ) as response:
            if response.status_code >= 400:
                response.failure(f"workspace_list failed: {response.text}")
                if self.environment.stats.total.num_failures == 1:
                    print("[ALERT] First load failed in LoginAndWorkspaceUser workspace_list")
                # Do not stop the user here; let Locust record the failure and continue

                
