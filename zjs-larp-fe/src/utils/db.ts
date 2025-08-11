// db.ts
import Dexie, { type EntityTable } from "dexie";

interface Resource {
  id: number;
  name: string;
  type: string; // audio img
  base64: string;
}

interface VNumber {
  id: number;
  v_number: number;
}

const db = new Dexie("resource") as Dexie & {
  resource: EntityTable<
    Resource,
    "id" // primary key "id" (for the typings only)
  >;
};

const vDb = new Dexie("v_number") as Dexie & {
  v_number: EntityTable<
    VNumber,
    "id" // primary key "id" (for the typings only)
  >;
};

// Schema declaration:
db.version(2).stores({
  resource: "++id, name, type, base64", // primary key "id" (for the runtime!)
});

vDb.version(2).stores({
  v_number: "++id, v_number", // primary key "id" (for the runtime!)
});

export type { Resource, VNumber };
export { db, vDb };
