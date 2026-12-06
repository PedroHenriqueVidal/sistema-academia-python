CREATE OR REPLACE VIEW vw_resumo_planos AS
SELECT
    p.id_plano,
    p.nome_plano,
    p.valor_mensal,
    COUNT(a.id_aluno) AS quantidade_alunos,
    COUNT(a.id_aluno) * p.valor_mensal AS receita_mensal_estimada
FROM Plano AS p
LEFT JOIN Aluno AS a ON a.id_plano = p.id_plano
GROUP BY p.id_plano, p.nome_plano, p.valor_mensal;

CREATE OR REPLACE VIEW vw_painel_alunos AS
SELECT
    a.id_aluno,
    a.id_plano,
    a.nome AS nome_aluno,
    a.cpf,
    a.email,
    a.telefone,
    a.data_nascimento,
    p.nome_plano,
    COUNT(t.id_treino) AS total_treinos,
    avaliacao_recente.data_avaliacao AS data_ultima_avaliacao,
    avaliacao_recente.peso AS peso_ultima_avaliacao
FROM Aluno AS a
JOIN Plano AS p ON p.id_plano = a.id_plano
LEFT JOIN Treino AS t ON t.id_aluno = a.id_aluno
LEFT JOIN LATERAL (
    SELECT af.data_avaliacao, af.peso
    FROM Avaliacao_Fisica AS af
    WHERE af.id_aluno = a.id_aluno
    ORDER BY af.data_avaliacao DESC, af.id_avaliacao DESC
    LIMIT 1
) AS avaliacao_recente ON TRUE
GROUP BY
    a.id_aluno,
    a.id_plano,
    a.nome,
    a.cpf,
    a.email,
    a.telefone,
    a.data_nascimento,
    p.nome_plano,
    avaliacao_recente.data_avaliacao,
    avaliacao_recente.peso;
