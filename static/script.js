let processCount = 0;
const processList = document.getElementById("processList");
const resultTable = document.querySelector("#resultTable tbody");
const ctx = document.getElementById("ganttChart").getContext("2d");
let ganttChart;

const algorithmSelect = document.getElementById("algorithm");
const quantumInput = document.getElementById("quantum");
const quantumLabel = document.getElementById("quantumLabel");

algorithmSelect.addEventListener("change", () => {
  const algo = algorithmSelect.value;
  if (algo === "RR") {
    quantumInput.style.display = "inline-block";
    quantumLabel.style.display = "inline-block";
  } else {
    quantumInput.style.display = "none";
    quantumLabel.style.display = "none";
  }
});

document.getElementById("addProcess").addEventListener("click", () => {
  processCount++;
  const div = document.createElement("div");
  div.className = "proc-row";
  div.innerHTML = `
    <input type="text" placeholder="PID" value="P${processCount}" id="pid${processCount}">
    <input type="number" placeholder="Arrival" id="arrival${processCount}">
    <input type="number" placeholder="Burst" id="burst${processCount}">
    <input type="number" placeholder="Priority" id="priority${processCount}" value="0" title="Lower = higher priority">
  `;
  processList.appendChild(div);
});

document.getElementById("runBtn").addEventListener("click", async () => {
  const processes = [];
  for (let i = 1; i <= processCount; i++) {
    const pidEl = document.getElementById(`pid${i}`);
    const arrivalEl = document.getElementById(`arrival${i}`);
    const burstEl = document.getElementById(`burst${i}`);
    const priorityEl = document.getElementById(`priority${i}`);
    if (!pidEl || !arrivalEl || !burstEl) continue;
    const pid = pidEl.value || `P${i}`;
    const arrival = arrivalEl.value === "" ? 0 : parseInt(arrivalEl.value);
    const burst = burstEl.value === "" ? 0 : parseInt(burstEl.value);
    const priority = priorityEl ? (priorityEl.value === "" ? 0 : parseInt(priorityEl.value)) : 0;
    if (!isNaN(arrival) && !isNaN(burst)) {
      const p = { pid, arrival, burst };
      // include priority only if algorithm is priority
      p.priority = priority;
      processes.push(p);
    }
  }

  const algo = document.getElementById("algorithm").value;
  const quantum = parseInt(document.getElementById("quantum").value || 2);

  const res = await fetch("/schedule", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ algorithm: algo, processes, quantum })
  });

  const data = await res.json();
  if (data.error) {
    alert("Error: " + data.error);
    return;
  }
  showResults(data);
});

document.getElementById("compareBtn").addEventListener("click", async () => {
  const processes = [];
  for (let i = 1; i <= processCount; i++) {
    const pid = document.getElementById(`pid${i}`).value || `P${i}`;
    const arrival = parseInt(document.getElementById(`arrival${i}`).value);
    const burst = parseInt(document.getElementById(`burst${i}`).value);
    const priority = parseInt(document.getElementById(`priority${i}`).value || 0);
    if (!isNaN(arrival) && !isNaN(burst))
      processes.push({ pid, arrival, burst, priority });
  }

  const quantum = parseInt(document.getElementById("quantum").value || 2);
  const res = await fetch("/compare", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ processes, quantum })
  });

  const data = await res.json();
  showComparison(data);
});

let compareChart;
function showComparison(data) {
  const algos = Object.keys(data);
  const waitings = algos.map(a => data[a].avg_waiting);
  const turnarounds = algos.map(a => data[a].avg_turnaround);

  if (compareChart) compareChart.destroy();
  const ctx2 = document.getElementById("compareChart").getContext("2d");
  compareChart = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: algos,
      datasets: [
        {
          label: "Avg Waiting Time",
          data: waitings,
          backgroundColor: "#ff9800"
        },
        {
          label: "Avg Turnaround Time",
          data: turnarounds,
          backgroundColor: "#4caf50"
        }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: "top" },
        title: { display: true, text: "Algorithm Performance Comparison" }
      },
      scales: {
        y: { title: { display: true, text: "Time (units)" }, beginAtZero: true }
      }
    }
  });
}


function showResults(data) {
  // fill table
  resultTable.innerHTML = "";
  data.processes.forEach(p => {
    const priorityCell = p.priority !== undefined ? `<td>${p.priority}</td>` : `<td>-</td>`;
    const row = `<tr>
      <td>${p.pid}</td><td>${p.arrival}</td><td>${p.burst}</td>
      ${priorityCell}
      <td>${p.start}</td><td>${p.finish}</td><td>${p.waiting}</td><td>${p.turnaround}</td>
    </tr>`;
    resultTable.insertAdjacentHTML("beforeend", row);
  });

  document.getElementById("averages").innerText =
    `Avg Waiting: ${data.avg_waiting} | Avg Turnaround: ${data.avg_turnaround}`;

  // draw Gantt chart using gantt segments (ordered by start)
  const segments = (data.gantt || []).slice().sort((a,b) => a.start - b.start);
  const labels = segments.map(s => `${s.pid} (${s.start}-${s.finish})`);
  const durations = segments.map(s => s.duration);

  if (ganttChart) ganttChart.destroy();
  ganttChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Duration",
        data: durations,
        backgroundColor: "#00bcd4"
      }]
    },
    options: {
      indexAxis: "y",
      plugins: { legend: { display: false } },
      scales: {
        x: { title: { display: true, text: "Time (units)" } },
        y: { title: { display: false } }
      }
    }
  });
}
