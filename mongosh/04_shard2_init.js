const config = {
  _id: "shard2",
  members: [
    { _id: 0, host: "fb-shard2:27018" }
  ]
};

let iniciado = true;
try {
  rs.status();
} catch (e) {
  iniciado = false;
}

if (iniciado) {
  print("El shard2 ya estaba iniciado");
} else {
  print("Iniciando shard2");
  printjson(rs.initiate(config));
}

for (let i = 0; i < 60; i++) {
  if (db.hello().isWritablePrimary) {
    break;
  }
  sleep(1000);
}

print("Estado del shard2");
printjson(rs.status().members.map(m => ({
  name: m.name,
  state: m.stateStr,
  health: m.health
})));
