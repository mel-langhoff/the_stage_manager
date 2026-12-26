import os
import secrets
from dataclasses import asdict

from flask import Flask, jsonify, request

from .controller import StageManager


app = Flask(__name__)

manager = StageManager("inference")

TOKEN = os.environ.get(
    "STAGE_MANAGER_TOKEN"
) or secrets.token_urlsafe(32)


@app.before_request
def authorize():
    supplied = request.headers.get("X-Stage-Token", "")

    if not secrets.compare_digest(supplied, TOKEN):
        return jsonify({"error": "Unauthorized"}), 401


@app.get("/status")
def status():
    state = manager.status()

    if state["active"] is not None:
        state["active"] = asdict(state["active"])

    return jsonify(state)


@app.post("/jobs")
def submit_job():
    data = request.get_json()

    try:
        job = manager.submit(
            data["application"],
            data["workload"],
        )

        return jsonify(asdict(job)), 201

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


@app.post("/start")
def start_job():
    data = request.get_json()
    queue = manager.scheduler.queue

    if not queue or queue[0].id != data.get("job_id"):
        return jsonify({"error": "Job is not next"}), 409

    try:
        job = manager.start_next()

        if job is None:
            return jsonify({"error": "Scheduler busy"}), 409

        return jsonify(asdict(job))

    except (ValueError, RuntimeError, OSError) as error:
        return jsonify({"error": str(error)}), 409


@app.post("/finish")
def finish_job():
    data = request.get_json()

    try:
        manager.finish(data["job_id"])
        return jsonify({"status": "completed"})

    except (ValueError, KeyError) as error:
        return jsonify({"error": str(error)}), 400


if __name__ == "__main__":
    print("Stage Manager token:", TOKEN, flush=True)

    app.run(
        host="127.0.0.1",
        port=8765,
        threaded=False,
        debug=False,
    )