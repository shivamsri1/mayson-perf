from locust import HttpUser, task, SequentialTaskSet
from utils.yopmail import get_otp_from_yopmail
import random

class FullUserFlow(SequentialTaskSet):

    def signup(self):
        self.email = f"user{random.randint(1000,9999)}@yopmail.com"
        self.client.post("/sigma/api/v1/login/signup", json={"email": self.email, "password": "123456"})

    def send_otp(self):
        self.client.post("/sigma/api/v1/login/otp/send", json={"email": self.email})

    def verify_otp(self):
        otp = None
        for _ in range(5):
            otp = get_otp_from_yopmail(self.email)
            if otp:
                break
            self.sleep(2)
        if otp:
            self.client.post("/sigma/api/v1/login/otp/verify", json={"email": self.email, "otp": otp})

    def login(self):
        self.client.post("/sigma/api/v1/login/", json={"email": self.email, "password": "123456"})

    @task
    def run_full_flow(self):
        self.signup()
        self.send_otp()
        self.verify_otp()
        self.login()

class FullFlowUser(HttpUser):
    tasks = [FullUserFlow]
