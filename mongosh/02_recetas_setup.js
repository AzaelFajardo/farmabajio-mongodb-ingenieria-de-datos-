const target = db.getSiblingDB("farmabajio");

const validator = {
  $jsonSchema: {
    bsonType: "object",
    required: ["folio", "paciente", "medico", "fecha", "sucursal", "medicamentos"],
    properties: {
      folio: {
        bsonType: "string",
        description: "Folio unico de la receta"
      },
      paciente: {
        bsonType: "object",
        required: ["nombre", "edad", "sexo"],
        properties: {
          nombre: { bsonType: "string" },
          edad: { bsonType: "int", minimum: 0, maximum: 120 },
          sexo: { enum: ["F", "M", "X"] }
        }
      },
      medico: {
        bsonType: "object",
        required: ["nombre", "cedula"],
        properties: {
          nombre: { bsonType: "string" },
          cedula: { bsonType: "string" }
        }
      },
      fecha: { bsonType: "date" },
      sucursal: { enum: ["Aguascalientes", "Zacatecas", "Jalisco"] },
      medicamentos: {
        bsonType: "array",
        minItems: 1,
        items: {
          bsonType: "object",
          required: ["nombre", "dosis", "cantidad"],
          properties: {
            nombre: { bsonType: "string" },
            dosis: { bsonType: "string" },
            cantidad: { bsonType: "int", minimum: 1 },
            indicaciones: { bsonType: "string" }
          }
        }
      }
    }
  }
};

const existe = target.getCollectionNames().includes("recetas");

if (existe) {
  target.runCommand({
    collMod: "recetas",
    validator: validator,
    validationLevel: "strict",
    validationAction: "error"
  });
  print("Validador actualizado en la coleccion recetas");
} else {
  target.createCollection("recetas", {
    validator: validator,
    validationLevel: "strict",
    validationAction: "error"
  });
  print("Coleccion recetas creada con validador");
}

target.recetas.createIndex({ folio: 1 }, { unique: true, name: "uq_folio" });
print("Indice unico de folio listo");
printjson(target.recetas.getIndexes());
