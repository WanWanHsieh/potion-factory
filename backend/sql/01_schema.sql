-- 魔法藥水工廠：建表。全部為虛構資料。可重複執行，會清空 potion 這個 schema。
DROP SCHEMA IF EXISTS potion CASCADE;
CREATE SCHEMA potion;
SET search_path TO potion;

-- 藥水（產品主檔）
CREATE TABLE potions (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  code        text NOT NULL UNIQUE,
  name        text NOT NULL
);

-- 材料（物料主檔）
CREATE TABLE ingredients (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  code        text NOT NULL UNIQUE,
  name        text NOT NULL,
  unit        text NOT NULL CHECK (unit IN ('g', 'ml', 'piece'))
);

-- 咒語書用量（配方 / BOM）：每 100 瓶需要多少材料
CREATE TABLE recipe_items (
  potion_id      bigint NOT NULL REFERENCES potions,
  ingredient_id  bigint NOT NULL REFERENCES ingredients,
  qty_per_100    numeric(12,2) NOT NULL CHECK (qty_per_100 > 0),
  PRIMARY KEY (potion_id, ingredient_id)
);

-- 材料批號（物料批號）
CREATE TABLE ingredient_lots (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  lot_no         text NOT NULL UNIQUE,
  ingredient_id  bigint NOT NULL REFERENCES ingredients,
  supplier       text NOT NULL,
  received_on    date NOT NULL,
  expires_on     date NOT NULL,
  qty_received   numeric(12,2) NOT NULL CHECK (qty_received > 0),
  status         text NOT NULL CHECK (status IN ('released', 'quarantined')),
  CHECK (expires_on > received_on)
);

-- 熬製單（工單）
CREATE TABLE work_orders (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  wo_no        text NOT NULL UNIQUE,
  potion_id    bigint NOT NULL REFERENCES potions,
  cauldron     text NOT NULL CHECK (cauldron IN ('C1', 'C2', 'C3')),
  status       text NOT NULL CHECK (status IN ('planned', 'brewing', 'on_hold', 'completed', 'exploded')),
  planned_qty  integer NOT NULL CHECK (planned_qty > 0),
  due_date     date NOT NULL,
  started_at   timestamptz,
  finished_at  timestamptz,
  note         text
);

-- 投料紀錄：一列代表一次投料，同一批號可以分次投入
CREATE TABLE material_issues (
  id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  work_order_id      bigint NOT NULL REFERENCES work_orders,
  ingredient_lot_id  bigint NOT NULL REFERENCES ingredient_lots,
  qty                numeric(12,2) NOT NULL CHECK (qty > 0),
  issued_at          timestamptz NOT NULL
);

-- 藥水批號（成品批號）
CREATE TABLE potion_lots (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  lot_no         text NOT NULL UNIQUE,
  work_order_id  bigint NOT NULL REFERENCES work_orders,
  qty            integer NOT NULL CHECK (qty > 0),
  quality        text NOT NULL CHECK (quality IN ('pending', 'passed', 'failed')),
  shipped_to     text,          -- NULL 代表還在倉庫
  produced_on    date NOT NULL
);

CREATE INDEX ON work_orders (status, due_date);
CREATE INDEX ON material_issues (work_order_id);
CREATE INDEX ON material_issues (ingredient_lot_id);
CREATE INDEX ON potion_lots (work_order_id);
