# algorithms/__init__.py

def fcfs(processes):
    processes = sorted(processes, key=lambda x: x["arrival"])
    time = 0
    results = []
    for p in processes:
        start = max(time, p["arrival"])
        finish = start + p["burst"]
        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]
        results.append({
            "pid": p["pid"],
            "arrival": p["arrival"],
            "burst": p["burst"],
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround
        })
        time = finish

    return {
        "processes": results,
        "gantt": [{"pid": r["pid"], "start": r["start"], "finish": r["finish"], "duration": r["finish"]-r["start"]} for r in results],
        "avg_waiting": round(sum(r["waiting"] for r in results) / len(results), 2) if results else 0,
        "avg_turnaround": round(sum(r["turnaround"] for r in results) / len(results), 2) if results else 0
    }


def sjf_nonpreemptive(processes):
    # Non-preemptive shortest job first
    procs = [dict(p) for p in processes]
    n = len(procs)
    time = 0
    completed = 0
    results = []
    done = [False] * n

    while completed < n:
        # find arrived & not done with smallest burst
        candidates = [(i, procs[i]) for i in range(n) if (not done[i]) and procs[i]["arrival"] <= time]
        if not candidates:
            # jump time to next arrival
            next_arrival = min(p["arrival"] for i,p in enumerate(procs) if not done[i])
            time = next_arrival
            continue
        # choose smallest burst
        idx, chosen = min(candidates, key=lambda x: x[1]["burst"])
        start = max(time, chosen["arrival"])
        finish = start + chosen["burst"]
        waiting = start - chosen["arrival"]
        turnaround = finish - chosen["arrival"]
        results.append({
            "pid": chosen["pid"],
            "arrival": chosen["arrival"],
            "burst": chosen["burst"],
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround
        })
        time = finish
        done[idx] = True
        completed += 1

    return {
        "processes": results,
        "gantt": [{"pid": r["pid"], "start": r["start"], "finish": r["finish"], "duration": r["finish"]-r["start"]} for r in results],
        "avg_waiting": round(sum(r["waiting"] for r in results) / len(results), 2),
        "avg_turnaround": round(sum(r["turnaround"] for r in results) / len(results), 2)
    }


def round_robin(processes, quantum=2):
    # Preemptive Round Robin, record gantt segments
    procs = [dict(p) for p in processes]
    n = len(procs)
    time = 0
    queue = []
    remaining = {p["pid"]: p["burst"] for p in procs}
    arrival_map = {p["pid"]: p["arrival"] for p in procs}
    pid_to_obj = {p["pid"]: p for p in procs}
    arrived_pids = set()
    gantt = []
    completed = set()

    # helper to push newly arrived processes (by time)
    def add_arrivals(t):
        for p in procs:
            if p["arrival"] <= t and p["pid"] not in arrived_pids:
                queue.append(p["pid"])
                arrived_pids.add(p["pid"])

    add_arrivals(time)
    if not queue:
        # advance to earliest arrival
        if procs:
            time = min(p["arrival"] for p in procs)
            add_arrivals(time)

    # track first start and finish per process
    first_start = {}
    finish_time = {}

    while queue:
        pid = queue.pop(0)
        r = remaining[pid]
        if pid not in first_start:
            first_start[pid] = time
        exec_time = min(quantum, r)
        start = time
        finish = time + exec_time
        gantt.append({"pid": pid, "start": start, "finish": finish, "duration": exec_time})
        remaining[pid] -= exec_time
        time = finish
        # add any arrivals that came while running
        add_arrivals(time)
        if remaining[pid] > 0:
            queue.append(pid)
        else:
            finish_time[pid] = time
            completed.add(pid)
        # if queue empty but processes remain not arrived/completed, jump to next arrival
        if not queue and len(completed) < n:
            # find next not yet arrived pid
            not_arrived = [p for p in procs if p["pid"] not in arrived_pids]
            if not_arrived:
                next_arr = min(p["arrival"] for p in not_arrived)
                time = max(time, next_arr)
                add_arrivals(time)

    # build per-process summary
    results = []
    for p in procs:
        pid = p["pid"]
        start = first_start.get(pid, p["arrival"])
        finish = finish_time.get(pid, start)  # should exist
        waiting = (finish - p["arrival"] - p["burst"])
        turnaround = finish - p["arrival"]
        results.append({
            "pid": pid,
            "arrival": p["arrival"],
            "burst": p["burst"],
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround
        })

    return {
        "processes": results,
        "gantt": gantt,
        "avg_waiting": round(sum(r["waiting"] for r in results) / len(results), 2),
        "avg_turnaround": round(sum(r["turnaround"] for r in results) / len(results), 2)
    }


def priority_preemptive(processes):
    # Preemptive priority scheduling (lower number = higher priority)
    procs = [dict(p) for p in processes]
    n = len(procs)
    time = 0
    remaining = {p["pid"]: p["burst"] for p in procs}
    arrival_map = {p["pid"]: p["arrival"] for p in procs}
    priority_map = {p["pid"]: p.get("priority", 0) for p in procs}
    gantt = []
    completed = set()
    first_start = {}
    finish_time = {}

    while len(completed) < n:
        # select among arrived & not completed the one with highest priority (lowest number)
        candidates = [p for p in procs if p["arrival"] <= time and p["pid"] not in completed and remaining[p["pid"]] > 0]
        if not candidates:
            # advance to next arrival
            future = [p["arrival"] for p in procs if p["pid"] not in completed and remaining[p["pid"]] > 0]
            if not future:
                break
            time = min(future)
            continue
        # choose highest priority, tie-breaker arrival then burst
        chosen = min(candidates, key=lambda x: (priority_map.get(x["pid"], 0), x["arrival"], x["burst"]))
        pid = chosen["pid"]
        if pid not in first_start:
            first_start[pid] = time
        # execute 1 unit (time slice of 1) then re-evaluate (preemptive)
        start = time
        time += 1
        remaining[pid] -= 1
        gantt.append({"pid": pid, "start": start, "finish": time, "duration": 1})
        if remaining[pid] == 0:
            finish_time[pid] = time
            completed.add(pid)

    # per-process summary
    results = []
    for p in procs:
        pid = p["pid"]
        start = first_start.get(pid, p["arrival"])
        finish = finish_time.get(pid, start)
        waiting = (finish - p["arrival"] - p["burst"])
        turnaround = finish - p["arrival"]
        results.append({
            "pid": pid,
            "arrival": p["arrival"],
            "burst": p["burst"],
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround,
            "priority": priority_map.get(pid, 0)
        })

    return {
        "processes": results,
        "gantt": gantt,
        "avg_waiting": round(sum(r["waiting"] for r in results) / len(results), 2),
        "avg_turnaround": round(sum(r["turnaround"] for r in results) / len(results), 2)
    }
