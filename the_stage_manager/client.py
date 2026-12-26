import json
import os
from urllib.request import Request, urlopen


class StageManagerClient:
    def __init__(self, token=None):
        self.base_url = "http://127.0.0.1:8765"
        self.token = token or os.environ["STAGE_MANAGER_TOKEN"]

    def request(self, path, data=None):
        request = Request(
            self.base_url + path,
            data=json.dumps(data).encode() if data is not None else None,
            headers={
                "Content-Type": "application/json",
                "X-Stage-Token": self.token,
            },
        )

        with urlopen(request, timeout=180) as response:
            return json.load(response)

    def status(self):
        return self.request("/status")

    def submit(self, application, workload):
        return self.request("/jobs", {
            "application": application,
            "workload": workload,
        })

    def start(self, job_id):
        return self.request("/start", {"job_id": job_id})

    def finish(self, job_id):
        return self.request("/finish", {"job_id": job_id})


if __name__ == "__main__":
    from getpass import getpass

    client = StageManagerClient(
        getpass("Stage Manager token: ")
    )

    print(json.dumps(client.status(), indent=2))