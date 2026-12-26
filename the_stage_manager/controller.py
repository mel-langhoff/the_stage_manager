from .coordinator import Coordinator
from .scheduler import Scheduler


class StageManager:
    def __init__(self, profile="development", coordinator=None):
        self.scheduler = Scheduler(profile)
        self.coordinator = coordinator or Coordinator()

    def submit(self, application, workload):
        return self.scheduler.submit(application, workload)

    def start_next(self):
        job = self.scheduler.start_next()

        if job is None:
            return None

        try:
            if job.workload == "chat":
                self.coordinator.before_chat()

            elif job.workload == "generation":
                if self.coordinator.comfy_idle() is not True:
                    raise RuntimeError("ComfyUI is busy or unavailable")

                self.coordinator.before_flux()

            elif job.workload == "training":
                self.coordinator.before_flux()
                self.coordinator.release_flux(required=True)

            return job

        except Exception:
            self.scheduler.finish(job.id)
            raise

    def finish(self, job_id):
        self.scheduler.finish(job_id)

    def status(self):
        return self.scheduler.status()