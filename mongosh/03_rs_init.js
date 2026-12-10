const config = {
  _id: "rs0",
  members: [
    { _id: 0, host: "fb-rs1:27017" },
    { _id: 1, host: "fb-rs2:27017" },
    { _id: 2, host: "fb-rs3:27017" }
  ]
};

let iniciado = true;
try {
  rs.status();
} catch (e) {
  iniciado = false;
}

if (iniciado) {
  print("El replica set ya estaba iniciado");
} else {
  print("Iniciando replica set rs0");
  printjson(rs.initiate(config));
}

let primario = false;
for (let i = 0; i < 60; i++) {
  try {
    const estado = rs.status();
    if (estado.members.some(m => m.stateStr === "PRIMARY")) {
      primario = true;
      break;
    }
  } catch (e) {
    // Esperando a que el replica set responda
  }
  sleep(1000);
}

if (!primario) {
  print("No se detecto un primario despues de 60 segundos");
  quit(1);
}

print("Miembros del replica set");
printjson(rs.status().members.map(m => ({
  name: m.name,
  state: m.stateStr,
  health: m.health
})));
