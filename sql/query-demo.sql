CREATE TEMP TABLE demo_trades (
    trade_id bigint PRIMARY KEY,
    portfolio_id integer NOT NULL,
    quantity integer NOT NULL,
    price numeric(12, 2) NOT NULL,
    settlement_date date NOT NULL
);

INSERT INTO demo_trades
SELECT id, id % 1000, 10 + id % 300, (2000 + id % 25000) / 100.0,
       DATE '2026-06-01' + (id % 180)
FROM generate_series(1, 1000000) AS generated(id);

ANALYZE demo_trades;

EXPLAIN (ANALYZE, BUFFERS)
SELECT trade_id, quantity, price, settlement_date
FROM demo_trades
WHERE portfolio_id = 17 AND settlement_date >= DATE '2026-10-01'
ORDER BY settlement_date, trade_id
LIMIT 50;

CREATE INDEX demo_trades_portfolio_settlement
ON demo_trades (portfolio_id, settlement_date, trade_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT trade_id, quantity, price, settlement_date
FROM demo_trades
WHERE portfolio_id = 17 AND settlement_date >= DATE '2026-10-01'
ORDER BY settlement_date, trade_id
LIMIT 50;
