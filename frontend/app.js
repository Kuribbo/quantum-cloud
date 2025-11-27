const API = (window.location.hostname === 'localhost') ? 'http://localhost:8000' : `${window.location.protocol}//${window.location.host}`;

async function createCircuit() {
  const qasm = document.getElementById('qasm').value;
  const name = document.getElementById('name').value;
  const resp = await fetch(API + '/circuits', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({name, description: 'demo', qasm})
  });
  const data = await resp.json();
  document.getElementById('createResp').innerText = JSON.stringify(data, null, 2);
  listCircuits();
}

async function listCircuits() {
  const resp = await fetch(API + '/circuits');
  const data = await resp.json();
  const ul = document.getElementById('circuits');
  ul.innerHTML = '';
  data.forEach(c => {
    const li = document.createElement('li');
    li.innerText = `${c.id} - ${c.name}`;
    ul.appendChild(li);
  });
}

async function createJob() {
  const circuitId = parseInt(document.getElementById('circuitId').value);
  const resp = await fetch(API + '/jobs', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({circuit_id: circuitId})
  });
  const data = await resp.json();
  document.getElementById('jobResp').innerText = JSON.stringify(data, null, 2);
  listJobs();
}

async function listJobs() {
  const resp = await fetch(API + '/jobs');
  const data = await resp.json();
  const ul = document.getElementById('jobs');
  ul.innerHTML = '';
  data.forEach(j => {
    const li = document.createElement('li');
    li.innerText = `${j.id} - circuit:${j.circuit_id} status:${j.status} result:${j.result ? JSON.stringify(j.result) : 'n/a'}`;
    ul.appendChild(li);
  });
}

listCircuits();
listJobs();
