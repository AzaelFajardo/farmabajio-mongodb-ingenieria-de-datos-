const config = {
  _id: "cfg",
  configsvr: true,
  members: [
    { _id: 0, host: "fb-cfg:27019" }
  ]
};

let iniciado = true;
try {
  rs.status();
} catch (e) {
  iniciado = false;
}

if (iniciado) {
  print("El config server ya estaba iniciado");
} else {
  print("Iniciando config server cfg");
  printjson(rs.initiate(config));
}

for (let i = 0; i < 60; i++) {
  if (db.hello().isWritablePrimary) {
    break;
  }
  sleep(1000);
}

print("Estado del config server");
printjson(rs.status().members.map(m => ({
  name: m.name,
  state: m.stateStr,
  health: m.health
})));
