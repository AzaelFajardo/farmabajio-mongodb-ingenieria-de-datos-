const config = {
  _id: "shard1",
  members: [
    { _id: 0, host: "fb-shard1:27018" }
  ]
};

let iniciado = true;
try {
  rs.status();
} catch (e) {
  iniciado = false;
}

if (iniciado) {
  print("El shard1 ya estaba iniciado");
} else {
  print("Iniciando shard1");
  printjson(rs.initiate(config));
}

for (let i = 0; i < 60; i++) {
  if (db.hello().isWritablePrimary) {
    break;
  }
  sleep(1000);
}

print("Estado del shard1");
printjson(rs.status().members.map(m => ({
  name: m.name,
  state: m.stateStr,
  health: m.health
})));
