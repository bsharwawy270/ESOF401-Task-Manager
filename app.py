from flask import Response
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
import json
import logging
from itertools import count
from flask import Flask, jsonify, request

app = Flask(__name__)

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name
        })

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
app.logger.handlers = [handler]
app.logger.setLevel(logging.INFO)

tasks = []
task_ids = count(1)

@app.get("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.get("/tasks")
def get_tasks():
    app.logger.info("Tasks list requested")
    return jsonify(tasks), 200

@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        app.logger.warning("Task creation rejected: missing title")
        return jsonify({"error": "A non-empty title is required"}), 400

    task = {
        "id": next(task_ids),
        "title": title.strip(),
        "completed": False
    }
    tasks.append(task)
    app.logger.info(f"Task created: {task['id']}")
    return jsonify(task), 201

@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(index)
            app.logger.info(f"Task deleted: {task_id}")
            return jsonify({"message": "Task deleted"}), 200

    app.logger.warning(f"Task not found: {task_id}")
    return jsonify({"error": "Task not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

# Prometheus metrics
REQUEST_COUNT = Counter(
    "task_manager_http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"]
)

TASKS_IN_MEMORY = Gauge(
    "task_manager_tasks_in_memory",
    "Number of tasks currently stored in memory"
)

@app.after_request
def record_metrics(response):
    REQUEST_COUNT.labels(
        request.method,
        request.endpoint or "unknown",
        str(response.status_code)
    ).inc()

    TASKS_IN_MEMORY.set(len(tasks))

    return response


@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        mimetype=CONTENT_TYPE_LATEST
    )