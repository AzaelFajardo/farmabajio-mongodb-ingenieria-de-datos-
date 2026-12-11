function agregarShard(uri) {
  try {
    printjson(sh.addShard(uri));
  } catch (e) {
    print("El shard ya estaba agregado " + uri);
  }
}

agregarShard("shard1/fb-shard1:27018");
agregarShard("shard2/fb-shard2:27018");

sh.enableSharding("farmabajio");

const config = db.getSiblingDB("config");
config.settings.updateOne(
  { _id: "chunksize" },
  { $set: { value: 1 } },
  { upsert: true }
);

try {
  sh.shardCollection("farmabajio.ventas", { folio: "hashed" });
  print("Coleccion ventas shardeada por folio hashed");
} catch (e) {
  print("La coleccion ventas ya estaba shardeada");
}

print("Estado del cluster");
printjson(sh.status());
