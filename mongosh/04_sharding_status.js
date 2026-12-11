const cfg = db.getSiblingDB("config");

print("Shards");
printjson(cfg.shards.find({}, { _id: 1, host: 1 }).toArray());

const coleccion = cfg.collections.findOne({ _id: "farmabajio.ventas" });
print("Shard key de ventas");
printjson(coleccion.key);

print("Chunks por shard");
printjson(cfg.chunks.aggregate([
  { $group: { _id: "$shard", nChunks: { $sum: 1 } } },
  { $sort: { _id: 1 } }
]).toArray());
