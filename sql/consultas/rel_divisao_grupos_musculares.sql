WITH grupos_existentes AS (
    SELECT DISTINCT grupo_muscular
    FROM Exercicio
)
SELECT a.id_aluno, a.nome AS nome_aluno
FROM Aluno AS a
WHERE NOT EXISTS (
    SELECT 1
    FROM grupos_existentes AS g
    WHERE NOT EXISTS (
        SELECT 1
        FROM Treino AS t
        JOIN Item_Treino AS it ON it.id_treino = t.id_treino
        JOIN Exercicio AS e ON e.id_exercicio = it.id_exercicio
        WHERE t.id_aluno = a.id_aluno
          AND e.grupo_muscular = g.grupo_muscular
    )
)
ORDER BY a.id_aluno;
