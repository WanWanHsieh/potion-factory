-- 魔法藥水工廠：假資料。先執行 01_schema.sql。故事中的「今天」是 2027-01-08。
SET search_path TO potion;
SET timezone TO 'Asia/Taipei';
BEGIN;

INSERT INTO potions (code, name) VALUES
  ('HEAL', '治療藥水'), ('FLY', '飛行藥水'), ('INVIS', '隱形藥水'), ('LUCK', '幸運藥水');

INSERT INTO ingredients (code, name, unit) VALUES
  ('DRAGON', '龍鱗粉', 'g'), ('MOON', '月光草', 'g'), ('SUN', '日光草', 'g'), ('PHOENIX', '鳳凰羽', 'piece'),
  ('DEW', '晨露', 'ml'), ('CLOUD', '雲絮', 'g'), ('CLOVER', '四葉草', 'piece'), ('SHADOW', '影子粉', 'g');

INSERT INTO recipe_items (potion_id, ingredient_id, qty_per_100)
SELECT p.id, i.id, v.qty
FROM (VALUES
  ('HEAL', 'MOON', 500), ('HEAL', 'PHOENIX', 10), ('HEAL', 'DEW', 2000),
  ('FLY', 'CLOUD', 300), ('FLY', 'DRAGON', 200), ('FLY', 'DEW', 1500),
  ('INVIS', 'SHADOW', 400), ('INVIS', 'MOON', 250), ('INVIS', 'DRAGON', 100), ('INVIS', 'DEW', 1800),
  ('LUCK', 'CLOVER', 100), ('LUCK', 'SUN', 300), ('LUCK', 'DEW', 2000)
) AS v(potion, ingredient, qty)
JOIN potions p ON p.code = v.potion
JOIN ingredients i ON i.code = v.ingredient;

INSERT INTO ingredient_lots (lot_no, ingredient_id, supplier, received_on, expires_on, qty_received, status)
SELECT v.lot_no, i.id, v.supplier, v.received_on::date, v.expires_on::date, v.qty, v.status
FROM (VALUES
  ('DRG-701', 'DRAGON',  '北嶺龍穴',   '2026-12-01', '2027-12-01',  1000, 'released'),
  ('DRG-702', 'DRAGON',  '黑市龍商',   '2026-12-15', '2027-12-15',  1000, 'quarantined'),
  ('DRG-703', 'DRAGON',  '北嶺龍穴',   '2027-01-07', '2028-01-07',  1000, 'released'),
  ('MOON-701', 'MOON',   '月見溫室',   '2026-12-05', '2027-01-05',  1500, 'released'),
  ('MOON-702', 'MOON',   '月見溫室',   '2027-01-04', '2027-02-04',  2000, 'released'),
  ('SUN-701', 'SUN',     '向陽農場',   '2026-12-20', '2027-03-20',  2000, 'released'),
  ('PHX-701', 'PHOENIX', '不死鳥牧場', '2026-12-10', '2027-12-10',   100, 'released'),
  ('DEW-701', 'DEW',     '晨霧採集隊', '2026-12-20', '2027-01-20',  8000, 'released'),
  ('DEW-702', 'DEW',     '晨霧採集隊', '2027-01-03', '2027-02-03', 15000, 'released'),
  ('CLD-701', 'CLOUD',   '雲端牧羊人', '2026-12-12', '2027-06-12',  2000, 'released'),
  ('CLV-701', 'CLOVER',  '好運花圃',   '2026-12-18', '2027-02-18',   500, 'released'),
  ('SHD-701', 'SHADOW',  '暮色商行',   '2026-12-08', '2027-12-08',  3000, 'released')
) AS v(lot_no, ingredient, supplier, received_on, expires_on, qty, status)
JOIN ingredients i ON i.code = v.ingredient;

INSERT INTO work_orders (wo_no, potion_id, cauldron, status, planned_qty, due_date, started_at, finished_at, note)
SELECT v.wo_no, p.id, v.cauldron, v.status, v.qty, v.due::date, v.started::timestamptz, v.finished::timestamptz, v.note
FROM (VALUES
  ('WO-001', 'HEAL',  'C1', 'completed', 100, '2026-12-30', '2026-12-29 09:00', '2026-12-29 16:00', NULL),
  ('WO-002', 'FLY',   'C2', 'completed', 100, '2027-01-04', '2027-01-03 09:00', '2027-01-04 11:00', NULL),
  ('WO-003', 'INVIS', 'C3', 'completed', 100, '2027-01-05', '2027-01-04 09:00', '2027-01-05 10:00', NULL),
  ('WO-004', 'LUCK',  'C1', 'completed', 100, '2027-01-05', '2027-01-04 10:00', '2027-01-05 15:00', NULL),
  ('WO-005', 'HEAL',  'C2', 'exploded',  100, '2027-01-06', '2027-01-05 09:00', '2027-01-05 09:42', '大釜爆炸，屋頂已修好'),
  ('WO-006', 'FLY',   'C3', 'completed', 200, '2027-01-07', '2027-01-06 09:00', '2027-01-08 09:30', '晚一天完成'),
  ('WO-007', 'INVIS', 'C1', 'brewing',   200, '2027-01-07', '2027-01-06 13:00', NULL, NULL),
  ('WO-008', 'HEAL',  'C2', 'completed', 100, '2027-01-08', '2027-01-07 09:00', '2027-01-07 17:00', NULL),
  ('WO-009', 'LUCK',  'C2', 'on_hold',   100, '2027-01-06', '2027-01-05 14:00', NULL, '等待大釜維修'),
  ('WO-010', 'FLY',   'C3', 'brewing',   100, '2027-01-08', '2027-01-08 10:00', NULL, NULL),
  ('WO-011', 'INVIS', 'C1', 'planned',   100, '2027-01-12', NULL, NULL, NULL),
  ('WO-012', 'HEAL',  'C2', 'planned',   200, '2027-01-07', NULL, NULL, NULL)
) AS v(wo_no, potion, cauldron, status, qty, due, started, finished, note)
JOIN potions p ON p.code = v.potion
ORDER BY v.wo_no;

INSERT INTO material_issues (work_order_id, ingredient_lot_id, qty, issued_at)
SELECT w.id, l.id, v.qty, v.issued_at::timestamptz
FROM (VALUES
  ('WO-001', 'MOON-701', 500, '2026-12-29 09:10'), ('WO-001', 'PHX-701', 10, '2026-12-29 09:20'), ('WO-001', 'DEW-701', 2000, '2026-12-29 09:30'),
  ('WO-002', 'CLD-701', 300, '2027-01-03 09:10'), ('WO-002', 'DRG-702', 200, '2027-01-03 09:20'), ('WO-002', 'DEW-701', 1500, '2027-01-03 09:30'),
  ('WO-003', 'SHD-701', 400, '2027-01-04 09:10'), ('WO-003', 'MOON-701', 250, '2027-01-04 09:20'),
  ('WO-003', 'DRG-702', 60, '2027-01-04 09:30'), ('WO-003', 'DRG-702', 40, '2027-01-04 11:00'), ('WO-003', 'DEW-701', 1800, '2027-01-04 11:10'),
  ('WO-004', 'CLV-701', 100, '2027-01-04 10:10'), ('WO-004', 'SUN-701', 300, '2027-01-04 10:20'), ('WO-004', 'DEW-701', 2000, '2027-01-04 10:30'),
  ('WO-005', 'PHX-701', 10, '2027-01-05 09:10'), ('WO-005', 'DEW-702', 2000, '2027-01-05 09:20'), ('WO-005', 'SUN-701', 500, '2027-01-05 09:40'),
  ('WO-006', 'CLD-701', 600, '2027-01-06 09:10'), ('WO-006', 'DRG-701', 400, '2027-01-06 09:20'), ('WO-006', 'DEW-702', 3000, '2027-01-06 09:30'),
  ('WO-007', 'SHD-701', 800, '2027-01-06 13:10'), ('WO-007', 'MOON-702', 500, '2027-01-06 13:20'),
  ('WO-007', 'DRG-702', 50, '2027-01-06 13:30'), ('WO-007', 'DRG-701', 150, '2027-01-06 13:35'), ('WO-007', 'DEW-702', 3600, '2027-01-06 13:50'),
  ('WO-008', 'MOON-701', 500, '2027-01-07 09:10'), ('WO-008', 'PHX-701', 10, '2027-01-07 09:20'), ('WO-008', 'DEW-702', 2000, '2027-01-07 09:30'),
  ('WO-009', 'CLV-701', 100, '2027-01-05 14:10'),
  ('WO-010', 'CLD-701', 300, '2027-01-08 10:10'), ('WO-010', 'DEW-702', 1500, '2027-01-08 10:20')
) AS v(wo_no, lot_no, qty, issued_at)
JOIN work_orders w ON w.wo_no = v.wo_no
JOIN ingredient_lots l ON l.lot_no = v.lot_no
ORDER BY v.issued_at::timestamptz;

INSERT INTO potion_lots (lot_no, work_order_id, qty, quality, shipped_to, produced_on)
SELECT v.lot_no, w.id, v.qty, v.quality, v.shipped_to, v.produced_on::date
FROM (VALUES
  ('HEAL-001',  'WO-001', 100, 'passed',  '王城醫院', '2026-12-29'),
  ('FLY-001',   'WO-002',  60, 'passed',  '掃帚快遞', '2027-01-04'),
  ('FLY-002',   'WO-002',  40, 'passed',  '天空郵局', '2027-01-04'),
  ('INVIS-001', 'WO-003', 100, 'passed',  NULL,       '2027-01-05'),
  ('LUCK-001',  'WO-004', 100, 'passed',  '占卜街商會', '2027-01-05'),
  ('FLY-003',   'WO-006', 200, 'passed',  NULL,       '2027-01-08'),
  ('HEAL-002',  'WO-008', 100, 'pending', NULL,       '2027-01-07')
) AS v(lot_no, wo_no, qty, quality, shipped_to, produced_on)
JOIN work_orders w ON w.wo_no = v.wo_no;

COMMIT;
