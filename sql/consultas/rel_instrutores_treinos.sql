SELECT
    i.id_instrutor,
    i.nome,
    i.cref,
    COUNT(t.id_treino) AS total_treinos
FROM Instrutor AS i
LEFT JOIN Treino AS t ON t.id_instrutor = i.id_instrutor
GROUP BY i.id_instrutor, i.nome, i.cref
HAVING COUNT(t.id_treino) <= %(max_treinos)s
ORDER BY i.id_instrutor;
