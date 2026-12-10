db.getMongo().setReadPref("secondary");

const target = db.getSiblingDB("farmabajio");
print("Lectura de recetas desde un secundario");
printjson(target.recetas.find(
  {},
  { _id: 0, folio: 1, "paciente.nombre": 1, sucursal: 1 }
).toArray());
