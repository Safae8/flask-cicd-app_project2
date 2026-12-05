from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

tasks = []
next_id = 1


def stats():
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    percent = round(done * 100 / total) if total else 0
    return {"total": total, "done": done, "pending": total - done, "percent": percent}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    return jsonify(tasks=tasks, stats=stats())


@app.route("/api/tasks", methods=["POST"])
def add_task():
    global next_id
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    priority = data.get("priority", "moyenne")

    if not title:
        return jsonify(error="Le titre est obligatoire"), 400
    if priority not in ("basse", "moyenne", "haute"):
        return jsonify(error="Priorité invalide"), 400

    task = {"id": next_id, "title": title, "priority": priority, "done": False}
    next_id += 1
    tasks.append(task)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def toggle_task(task_id):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            return jsonify(t)
    return jsonify(error="Tâche introuvable"), 404


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    for t in tasks:
        if t["id"] == task_id:
            tasks.remove(t)
            return jsonify(message="Tâche supprimée")
    return jsonify(error="Tâche introuvable"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)