SELECT
    e.grupo_muscular,
    COUNT(it.id_exercicio) AS total_exercicios_prescritos,
    COALESCE(SUM(it.series), 0) AS total_series,
    AVG(it.repeticoes) AS media_repeticoes,
    MAX(it.carga_kg) AS maior_carga_kg
FROM Exercicio AS e
LEFT JOIN Item_Treino AS it ON it.id_exercicio = e.id_exercicio
GROUP BY e.grupo_muscular
ORDER BY e.grupo_muscular;
