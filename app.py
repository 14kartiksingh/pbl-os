from flask import Flask, render_template, request, jsonify
from algorithms import fcfs, sjf_nonpreemptive, round_robin, priority_preemptive

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/schedule', methods=['POST'])
def schedule():
    data = request.json
    algo = data.get("algorithm", "FCFS")
    processes = data.get("processes", [])
    # optional quantum for RR
    quantum = data.get("quantum", 2)

    # normalize types
    for p in processes:
        # ensure required fields exist and are numbers
        p["arrival"] = int(p.get("arrival", 0))
        p["burst"] = int(p.get("burst", 0))
        if "priority" in p:
            try:
                p["priority"] = int(p.get("priority", 0))
            except:
                p["priority"] = 0

    if algo == "FCFS":
        return jsonify(fcfs(processes))
    elif algo == "SJF":
        return jsonify(sjf_nonpreemptive(processes))
    elif algo == "RR":
        return jsonify(round_robin(processes, quantum=int(quantum)))
    elif algo == "PRIORITY":
        return jsonify(priority_preemptive(processes))
    else:
        return jsonify({"error": "Unsupported algorithm"}), 400

@app.route('/compare', methods=['POST'])
def compare():
    data = request.json
    processes = data.get("processes", [])
    quantum = data.get("quantum", 2)

    for p in processes:
        p["arrival"] = int(p.get("arrival", 0))
        p["burst"] = int(p.get("burst", 0))
        if "priority" in p:
            try:
                p["priority"] = int(p.get("priority", 0))
            except:
                p["priority"] = 0

    result = {
        "FCFS": fcfs(processes),
        "SJF": sjf_nonpreemptive(processes),
        "RR": round_robin(processes, quantum=int(quantum)),
        "PRIORITY": priority_preemptive(processes)
    }

    comparison = {}
    for algo, data in result.items():
        comparison[algo] = {
            "avg_waiting": data["avg_waiting"],
            "avg_turnaround": data["avg_turnaround"]
        }

    return jsonify(comparison)


if __name__ == '__main__':
    app.run(debug=True)
