-- 第一關「長尾巴的飛行客」。先執行 01、02，做遊戲時再執行這個檔案。
-- 重跑 01、02 就會回到第一週的狀態。
SET search_path TO potion;
BEGIN;

-- 遊戲開始時還沒有人知道龍鱗粉有問題，所以先解除封印，也換掉太明顯的供應商名稱
UPDATE ingredient_lots SET status = 'released', supplier = '南谷龍商' WHERE lot_no = 'DRG-702';

-- 關卡：只存元凶批號，召回範圍由追溯查詢算出。不要讓 AI 精靈的工具讀到這張表。
CREATE TABLE game_cases (
  id              integer PRIMARY KEY,
  title           text NOT NULL,
  culprit_lot_id  bigint NOT NULL REFERENCES ingredient_lots
);
INSERT INTO game_cases (id, title, culprit_lot_id)
SELECT 1, '長尾巴的飛行客', id FROM ingredient_lots WHERE lot_no = 'DRG-702';

COMMIT;
