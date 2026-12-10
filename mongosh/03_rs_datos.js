const target = db.getSiblingDB("farmabajio");
target.recetas.drop();

const recetas = [
  {
    folio: "REC-RS-0001",
    paciente: { nombre: "Maria Garcia Lopez", edad: 34, sexo: "F" },
    medico: { nombre: "Dr. Garcia", cedula: "CED-1001" },
    fecha: new Date("2026-12-10T09:00:00Z"),
    sucursal: "Aguascalientes",
    medicamentos: [{ nombre: "Paracetamol", dosis: "500 mg", cantidad: 20 }]
  },
  {
    folio: "REC-RS-0002",
    paciente: { nombre: "Jose Lopez Martinez", edad: 45, sexo: "M" },
    medico: { nombre: "Dra. Lopez", cedula: "CED-1002" },
    fecha: new Date("2026-12-10T09:15:00Z"),
    sucursal: "Zacatecas",
    medicamentos: [{ nombre: "Ibuprofeno", dosis: "400 mg", cantidad: 10 }]
  },
  {
    folio: "REC-RS-0003",
    paciente: { nombre: "Ana Martinez Perez", edad: 29, sexo: "F" },
    medico: { nombre: "Dr. Martinez", cedula: "CED-1003" },
    fecha: new Date("2026-12-10T09:30:00Z"),
    sucursal: "Jalisco",
    medicamentos: [{ nombre: "Amoxicilina", dosis: "500 mg", cantidad: 21 }]
  },
  {
    folio: "REC-RS-0004",
    paciente: { nombre: "Luis Hernandez Torres", edad: 52, sexo: "M" },
    medico: { nombre: "Dra. Hernandez", cedula: "CED-1004" },
    fecha: new Date("2026-12-10T09:45:00Z"),
    sucursal: "Aguascalientes",
    medicamentos: [{ nombre: "Omeprazol", dosis: "20 mg", cantidad: 14 }]
  },
  {
    folio: "REC-RS-0005",
    paciente: { nombre: "Sofia Perez Ramirez", edad: 38, sexo: "F" },
    medico: { nombre: "Dr. Perez", cedula: "CED-1005" },
    fecha: new Date("2026-12-10T10:00:00Z"),
    sucursal: "Zacatecas",
    medicamentos: [{ nombre: "Metformina", dosis: "850 mg", cantidad: 30 }]
  }
];

target.recetas.insertMany(recetas);
print("Documentos insertados en el primario " + target.recetas.countDocuments());
printjson(target.recetas.find({}, { _id: 0, folio: 1, "paciente.nombre": 1, sucursal: 1 }).toArray());
