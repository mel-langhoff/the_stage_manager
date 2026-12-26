from collections import deque
from dataclasses import dataclass
from threading import Lock
from uuid import uuid4

from .profiles import get_profile


@dataclass(frozen=True)
class Job:
    id: str
    application: str
    workload: str


class Scheduler:
    def __init__(self, profile="desktop"):
        self.profile = get_profile(profile)
        self.queue = deque()
        self.active = None
        self.lock = Lock()

    def submit(self, application, workload):
        with self.lock:
            allowed = {
                "chat": self.profile.allow_chat,
                "generation": self.profile.allow_generation,
                "training": self.profile.allow_training,
            }

            if workload not in allowed:
                raise ValueError("Unknown workload")

            if not allowed[workload]:
                raise ValueError(
                    f"{workload} is not allowed in this profile"
                )

            job = Job(
                uuid4().hex,
                application,
                workload,
            )

            self.queue.append(job)
            return job

    def start_next(self):
        with self.lock:
            if self.active is not None or not self.queue:
                return None

            self.active = self.queue.popleft()
            return self.active

    def finish(self, job_id):
        with self.lock:
            if self.active is None or self.active.id != job_id:
                raise ValueError("Job is not active")

            self.active = None

    def status(self):
        with self.lock:
            return {
                "profile": self.profile.name,
                "active": self.active,
                "waiting": len(self.queue),
            }