-- ==================================================
-- Monitor de Preços — Schema inicial
-- Rodado automaticamente pelo PostgreSQL na primeira vez
-- ==================================================

-- Produtos que o usuário quer monitorar
CREATE TABLE IF NOT EXISTS produtos (
    id          SERIAL PRIMARY KEY,
    url         TEXT NOT NULL UNIQUE,
    nome        TEXT,
    ativo       BOOLEAN DEFAULT TRUE,
    criado_em   TIMESTAMPTZ DEFAULT NOW()
);

-- Cada coleta registrada (série temporal)
CREATE TABLE IF NOT EXISTS coletas (
    id           SERIAL PRIMARY KEY,
    produto_id   INT NOT NULL REFERENCES produtos(id) ON DELETE CASCADE,
    preco_avista NUMERIC(10,2),
    frete        NUMERIC(10,2) DEFAULT 0,
    preco_total  NUMERIC(10,2) GENERATED ALWAYS AS (preco_avista + frete) STORED,
    disponivel   BOOLEAN DEFAULT TRUE,
    coletado_em  TIMESTAMPTZ DEFAULT NOW()
);

-- Alertas disparados (evita repetir notificação)
CREATE TABLE IF NOT EXISTS alertas (
    id          SERIAL PRIMARY KEY,
    produto_id  INT NOT NULL REFERENCES produtos(id) ON DELETE CASCADE,
    preco       NUMERIC(10,2),
    enviado_em  TIMESTAMPTZ DEFAULT NOW()
);

-- Índices para queries do Metabase
CREATE INDEX IF NOT EXISTS idx_coletas_produto_id ON coletas(produto_id);
CREATE INDEX IF NOT EXISTS idx_coletas_coletado_em ON coletas(coletado_em DESC);
CREATE INDEX IF NOT EXISTS idx_alertas_produto_id ON alertas(produto_id);

-- View útil pro dashboard: último preço de cada produto
CREATE OR REPLACE VIEW v_ultimo_preco AS
SELECT DISTINCT ON (c.produto_id)
    p.id,
    p.nome,
    p.url,
    c.preco_avista,
    c.frete,
    c.preco_total,
    c.disponivel,
    c.coletado_em
FROM coletas c
JOIN produtos p ON p.id = c.produto_id
ORDER BY c.produto_id, c.coletado_em DESC;

-- View útil pro dashboard: mínimo histórico por produto
CREATE OR REPLACE VIEW v_minimo_historico AS
SELECT
    p.id,
    p.nome,
    MIN(c.preco_total) AS menor_preco,
    MAX(c.preco_total) AS maior_preco,
    ROUND(AVG(c.preco_total), 2) AS preco_medio,
    COUNT(*) AS total_coletas
FROM coletas c
JOIN produtos p ON p.id = c.produto_id
GROUP BY p.id, p.nome;
