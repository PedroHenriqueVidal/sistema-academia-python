SELECT
    a.id_aluno,
    a.nome AS nome_aluno,
    p.nome_plano,
    COUNT(af.id_avaliacao) AS total_avaliacoes
FROM Aluno AS a
JOIN Plano AS p ON p.id_plano = a.id_plano
LEFT JOIN Avaliacao_Fisica AS af ON af.id_aluno = a.id_aluno
GROUP BY a.id_aluno, a.nome, p.nome_plano
ORDER BY a.id_aluno;
