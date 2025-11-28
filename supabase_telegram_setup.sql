-- ============================================================================
-- SETUP PARA BOT TELEGRAM - SISTEMA DE APROVAÇÃO
-- ============================================================================
-- Execute este SQL no seu Supabase SQL Editor
-- ============================================================================

-- Tabela para armazenar mensagens aguardando aprovação no Telegram
CREATE TABLE IF NOT EXISTS mensagens_pendentes_aprovacao (
    id BIGSERIAL PRIMARY KEY,
    titulo TEXT,
    descricao TEXT,
    preco_atual DECIMAL(10, 2),
    link_produto TEXT,
    imagem_url TEXT,
    grupo_origem TEXT,
    grupo_origem_nome TEXT,
    status TEXT DEFAULT 'pendente',
    grupo_destino_id TEXT,
    criado_em TIMESTAMPTZ DEFAULT NOW(),
    aprovado_em TIMESTAMPTZ,
    enviado_em TIMESTAMPTZ,
    atualizado_em TIMESTAMPTZ
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_mensagens_pendentes_status
    ON mensagens_pendentes_aprovacao(status);

CREATE INDEX IF NOT EXISTS idx_mensagens_pendentes_criado
    ON mensagens_pendentes_aprovacao(criado_em DESC);

CREATE INDEX IF NOT EXISTS idx_mensagens_pendentes_grupo_origem
    ON mensagens_pendentes_aprovacao(grupo_origem);

-- Comentários para documentação
COMMENT ON TABLE mensagens_pendentes_aprovacao IS
    'Mensagens do WhatsApp aguardando aprovação via Telegram Bot';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.id IS
    'ID único da mensagem';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.titulo IS
    'Título do produto (extraído da mensagem)';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.descricao IS
    'Texto completo da mensagem original';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.preco_atual IS
    'Preço atual do produto';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.link_produto IS
    'Link do produto (sem afiliado)';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.imagem_url IS
    'URL da imagem do produto (pode ser Supabase Storage)';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.grupo_origem IS
    'ID do grupo de origem no WhatsApp';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.grupo_origem_nome IS
    'Nome do grupo de origem no WhatsApp';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.status IS
    'Status da mensagem: pendente, aprovada, enviada, excluida';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.grupo_destino_id IS
    'ID do grupo para onde a mensagem foi enviada (quando usa Enviar Agora)';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.criado_em IS
    'Data/hora de criação da mensagem';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.aprovado_em IS
    'Data/hora de aprovação da mensagem';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.enviado_em IS
    'Data/hora de envio da mensagem';

COMMENT ON COLUMN mensagens_pendentes_aprovacao.atualizado_em IS
    'Data/hora da última atualização';

-- ============================================================================
-- POLÍTICAS DE SEGURANÇA (RLS - Row Level Security)
-- ============================================================================

-- Habilitar RLS
ALTER TABLE mensagens_pendentes_aprovacao ENABLE ROW LEVEL SECURITY;

-- Política: Permitir todas as operações com service_role
CREATE POLICY "Permitir acesso completo com service_role"
ON mensagens_pendentes_aprovacao
FOR ALL
TO service_role
USING (true)
WITH CHECK (true);

-- Política: Permitir leitura autenticada (para API)
CREATE POLICY "Permitir leitura autenticada"
ON mensagens_pendentes_aprovacao
FOR SELECT
TO authenticated
USING (true);

-- Política: Permitir inserção autenticada
CREATE POLICY "Permitir inserção autenticada"
ON mensagens_pendentes_aprovacao
FOR INSERT
TO authenticated
WITH CHECK (true);

-- Política: Permitir atualização autenticada
CREATE POLICY "Permitir atualização autenticada"
ON mensagens_pendentes_aprovacao
FOR UPDATE
TO authenticated
USING (true)
WITH CHECK (true);

-- Política: Permitir exclusão autenticada
CREATE POLICY "Permitir exclusão autenticada"
ON mensagens_pendentes_aprovacao
FOR DELETE
TO authenticated
USING (true);

-- ============================================================================
-- FUNÇÕES ÚTEIS
-- ============================================================================

-- Função para limpar mensagens antigas (executar periodicamente)
CREATE OR REPLACE FUNCTION limpar_mensagens_antigas()
RETURNS INTEGER AS $$
DECLARE
    deletados INTEGER;
BEGIN
    -- Deletar mensagens enviadas há mais de 30 dias
    DELETE FROM mensagens_pendentes_aprovacao
    WHERE status IN ('enviada', 'excluida', 'aprovada')
    AND enviado_em < NOW() - INTERVAL '30 days';

    GET DIAGNOSTICS deletados = ROW_COUNT;

    RETURN deletados;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION limpar_mensagens_antigas() IS
    'Remove mensagens enviadas/excluídas há mais de 30 dias';

-- Função para obter estatísticas
CREATE OR REPLACE FUNCTION estatisticas_mensagens()
RETURNS TABLE (
    total_pendentes BIGINT,
    total_aprovadas BIGINT,
    total_enviadas BIGINT,
    total_excluidas BIGINT,
    pendentes_hoje BIGINT,
    enviadas_hoje BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*) FILTER (WHERE status = 'pendente') AS total_pendentes,
        COUNT(*) FILTER (WHERE status = 'aprovada') AS total_aprovadas,
        COUNT(*) FILTER (WHERE status = 'enviada') AS total_enviadas,
        COUNT(*) FILTER (WHERE status = 'excluida') AS total_excluidas,
        COUNT(*) FILTER (WHERE status = 'pendente' AND criado_em::date = CURRENT_DATE) AS pendentes_hoje,
        COUNT(*) FILTER (WHERE status = 'enviada' AND enviado_em::date = CURRENT_DATE) AS enviadas_hoje
    FROM mensagens_pendentes_aprovacao;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION estatisticas_mensagens() IS
    'Retorna estatísticas das mensagens de aprovação';

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Trigger para atualizar automaticamente atualizado_em
CREATE OR REPLACE FUNCTION atualizar_timestamp_modificacao()
RETURNS TRIGGER AS $$
BEGIN
    NEW.atualizado_em = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_atualizar_modificacao
    BEFORE UPDATE ON mensagens_pendentes_aprovacao
    FOR EACH ROW
    EXECUTE FUNCTION atualizar_timestamp_modificacao();

COMMENT ON TRIGGER trigger_atualizar_modificacao ON mensagens_pendentes_aprovacao IS
    'Atualiza automaticamente o campo atualizado_em';

-- ============================================================================
-- VIEWS ÚTEIS
-- ============================================================================

-- View: Mensagens pendentes com prioridade
CREATE OR REPLACE VIEW v_mensagens_pendentes_prioritarias AS
SELECT
    id,
    titulo,
    descricao,
    preco_atual,
    link_produto,
    imagem_url,
    grupo_origem_nome,
    criado_em,
    -- Calcular prioridade: mais antigas = maior prioridade
    EXTRACT(EPOCH FROM (NOW() - criado_em)) / 3600 AS horas_pendente,
    CASE
        WHEN preco_atual > 500 THEN 'ALTA'
        WHEN preco_atual > 200 THEN 'MÉDIA'
        ELSE 'BAIXA'
    END AS prioridade_preco
FROM mensagens_pendentes_aprovacao
WHERE status = 'pendente'
ORDER BY criado_em ASC;

COMMENT ON VIEW v_mensagens_pendentes_prioritarias IS
    'View com mensagens pendentes ordenadas por prioridade';

-- View: Estatísticas por grupo de origem
CREATE OR REPLACE VIEW v_estatisticas_por_grupo AS
SELECT
    grupo_origem_nome,
    COUNT(*) FILTER (WHERE status = 'pendente') AS pendentes,
    COUNT(*) FILTER (WHERE status = 'aprovada') AS aprovadas,
    COUNT(*) FILTER (WHERE status = 'enviada') AS enviadas,
    COUNT(*) FILTER (WHERE status = 'excluida') AS excluidas,
    COUNT(*) AS total,
    MAX(criado_em) AS ultima_mensagem
FROM mensagens_pendentes_aprovacao
GROUP BY grupo_origem_nome
ORDER BY total DESC;

COMMENT ON VIEW v_estatisticas_por_grupo IS
    'Estatísticas agrupadas por grupo de origem';

-- ============================================================================
-- DADOS INICIAIS (OPCIONAL)
-- ============================================================================

-- Inserir mensagem de teste (comentado por padrão)
-- UNCOMMENT para testar
/*
INSERT INTO mensagens_pendentes_aprovacao (
    titulo,
    descricao,
    preco_atual,
    link_produto,
    grupo_origem,
    grupo_origem_nome,
    status
) VALUES (
    'Produto de Teste',
    'Esta é uma mensagem de teste para o bot Telegram',
    99.90,
    'https://www.mercadolivre.com.br/produto-teste',
    '123456789@g.us',
    'Grupo de Teste',
    'pendente'
);
*/

-- ============================================================================
-- VERIFICAÇÕES FINAIS
-- ============================================================================

-- Verificar se a tabela foi criada
SELECT
    'Tabela criada com sucesso!' AS status,
    COUNT(*) AS total_colunas
FROM information_schema.columns
WHERE table_name = 'mensagens_pendentes_aprovacao';

-- Verificar índices
SELECT
    indexname AS indice,
    indexdef AS definicao
FROM pg_indexes
WHERE tablename = 'mensagens_pendentes_aprovacao';

-- Verificar políticas RLS
SELECT
    policyname AS politica,
    cmd AS comando,
    qual AS condicao
FROM pg_policies
WHERE tablename = 'mensagens_pendentes_aprovacao';

-- ============================================================================
-- MANUTENÇÃO RECOMENDADA
-- ============================================================================

-- Executar periodicamente (pode criar um cron job no Supabase):
-- SELECT limpar_mensagens_antigas();

-- Verificar estatísticas:
-- SELECT * FROM estatisticas_mensagens();

-- Ver mensagens prioritárias:
-- SELECT * FROM v_mensagens_pendentes_prioritarias LIMIT 10;

-- Ver estatísticas por grupo:
-- SELECT * FROM v_estatisticas_por_grupo;

-- ============================================================================
-- FIM DO SCRIPT
-- ============================================================================

SELECT '✅ Setup do Telegram Bot concluído com sucesso!' AS resultado;
