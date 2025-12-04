from locust import HttpUser, task, between


class ContactSubmissionsUser(HttpUser):
    """
    Simple Locust user that repeatedly calls the contact_submissions GET API.

    Usage example (headless stress test):
      locust -f locust_contact_submissions_get.py ^
        --host=https://cc1fbde45ead-in-south-01.mayson.dev ^
        -u 100 -r 10 --run-time 5m --headless ^
        --html=contact_submissions_report.html
    """

    # Adjust the wait_time to control how often each user hits the API
    wait_time = between(1, 3)

    @task
    def get_contact_submissions(self):
        """
        Hit the given GET endpoint and mark failures explicitly when status != 2xx.
        """
        endpoint = (
            "/eu-west-1-backstractelb-aee873-coll-bde99962fc2d4d84813ff08de1a0aa87"
            "/api/contact_submissions/"
        )

        with self.client.get(
            endpoint,
            name="contact_submissions_get",
            catch_response=True,
        ) as response:
            # Treat any non-2xx as a failure for the load test
            if not (200 <= response.status_code < 300):
                response.failure(
                    f"contact_submissions GET failed: "
                    f"{response.status_code} {response.text}"
                )


