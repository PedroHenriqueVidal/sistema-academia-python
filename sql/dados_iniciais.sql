INSERT INTO Plano (nome_plano, valor_mensal, duracao_meses) VALUES
('Mensal Básico', 89.90, 1),
('Trimestral', 249.00, 3),
('Semestral', 450.00, 6),
('Anual Black', 840.00, 12),
('Estudante UFC', 69.90, 1),
('Diária Avulsa', 25.00, 1),
('Convênio Empresa', 79.90, 1),
('Mensal Musculação + Lutas', 139.90, 1),
('Semestral Família', 780.00, 6),
('Anual VIP Personal', 1490.00, 12) ON CONFLICT DO NOTHING;

INSERT INTO Aluno (id_plano, nome, cpf, email, telefone, data_nascimento) VALUES
(5, 'Lia Nuvem do Vale', '90000000001', 'lia.nuvem@example.invalid', '00000000001', '2001-04-02'),
(5, 'Téo Farol das Dunas', '90000000002', 'teo.farol@example.invalid', '00000000002', '1999-08-15'),
(5, 'Mira Sol de Cedro', '90000000003', 'mira.cedro@example.invalid', '00000000003', '2000-01-20'),
(2, 'Nilo Vento Sereno', '90000000004', 'nilo.vento@example.invalid', '00000000004', '1998-09-08'),
(3, 'Bia Lagoa Azul', '90000000005', 'bia.lagoa@example.invalid', '00000000005', '2002-03-12'),
(5, 'Caio Brisa do Norte', '90000000006', 'caio.brisa@example.invalid', '00000000006', '1997-11-30'),
(1, 'Iara Monte Claro', '90000000007', 'iara.monte@example.invalid', '00000000007', '2003-07-19'),
(4, 'Zeca Pinhais de Prata', '90000000008', 'zeca.pinhais@example.invalid', '00000000008', '1996-12-05'),
(2, 'Luma Rio Pequeno', '90000000009', 'luma.rio@example.invalid', '00000000009', '1995-05-22'),
(4, 'Davi Estrela do Campo', '90000000010', 'davi.estrela@example.invalid', '00000000010', '1994-10-14') ON CONFLICT DO NOTHING;

INSERT INTO Instrutor (nome, cref, email, telefone) VALUES
('Olmo Serra Lunar', 'FICT-001', 'olmo.serra@example.invalid', '00000010001'),
('Rita Mar de Vidro', 'FICT-002', 'rita.mar@example.invalid', '00000010002'),
('Noa Campo Dourado', 'FICT-003', 'noa.campo@example.invalid', '00000010003'),
('Lena Bosque Azul', 'FICT-004', 'lena.bosque@example.invalid', '00000010004'),
('Ivo Pedra Mansa', 'FICT-005', 'ivo.pedra@example.invalid', '00000010005'),
('Sol Vale das Nuvens', 'FICT-006', 'sol.vale@example.invalid', '00000010006'),
('Teo Horizonte Calmo', 'FICT-007', 'teo.horizonte@example.invalid', '00000010007'),
('Nara Flor de Areia', 'FICT-008', 'nara.flor@example.invalid', '00000010008'),
('Eli Cedro do Mar', 'FICT-009', 'eli.cedro@example.invalid', '00000010009'),
('Malu Vento de Outono', 'FICT-010', 'malu.vento@example.invalid', '00000010010') ON CONFLICT DO NOTHING;

INSERT INTO Avaliacao_Fisica (id_aluno, id_instrutor, data_avaliacao, peso, altura, percentual_gordura) VALUES
(1, 1, '2026-08-10', 72.50, 1.75, 14.20),
(1, 1, '2026-11-10', 74.00, 1.75, 12.80),
(2, 2, '2026-09-01', 80.20, 1.80, 18.50),
(3, 3, '2026-09-05', 68.00, 1.72, 15.00),
(4, 2, '2026-09-10', 58.40, 1.63, 21.30),
(5, 3, '2026-09-15', 62.10, 1.68, 22.00),
(6, 4, '2026-09-20', 85.00, 1.82, 19.40),
(7, 1, '2026-10-01', 55.00, 1.60, 20.10),
(8, 5, '2026-10-05', 91.30, 1.85, 24.50),
(9, 4, '2026-10-12', 66.80, 1.62, 26.70) ON CONFLICT DO NOTHING;

INSERT INTO Treino (id_aluno, id_instrutor, objetivo, data_criacao) VALUES
(1, 1, 'Hipertrofia Membros Superiores', '2026-08-12'),
(1, 1, 'Força e Resistência Inferiores', '2026-08-12'),
(2, 2, 'Hipertrofia Geral ABC', '2026-09-02'),
(3, 3, 'Condicionamento Físico e Core', '2026-09-06'),
(4, 2, 'Tonificação e Glúteos', '2026-09-11'),
(5, 3, 'Emagrecimento e Resistência', '2026-09-16'),
(6, 4, 'Ganho de Massa Muscular', '2026-09-21'),
(7, 1, 'Definição Muscular', '2026-10-02'),
(8, 5, 'Redução de Percentual de Gordura', '2026-10-06'),
(9, 4, 'Saúde e Mobilidade Articular', '2026-10-13') ON CONFLICT DO NOTHING;

INSERT INTO Exercicio (nome_exercicio, grupo_muscular) VALUES
('Supino Reto com Barra', 'Peito'),
('Agachamento Livre', 'Pernas'),
('Puxada Frontal na Polia', 'Costas'),
('Desenvolvimento com Halteres', 'Ombros'),
('Rosca Direta com Barra W', 'Bíceps'),
('Tríceps Corda na Polia', 'Tríceps'),
('Leg Press 45 Graus', 'Pernas'),
('Remada Curvada', 'Costas'),
('Elevação Pélvica', 'Glúteos'),
('Prancha Isométrica', 'Abdômen') ON CONFLICT DO NOTHING;

INSERT INTO Item_Treino (id_treino, id_exercicio, series, repeticoes, carga_kg, ordem) VALUES
(1, 1, 4, 10, 60.00, 1),
(1, 3, 4, 12, 55.00, 2),
(1, 4, 3, 12, 16.00, 3),
(1, 5, 3, 10, 24.00, 4),
(2, 2, 4, 8, 90.00, 1),
(2, 7, 4, 12, 180.00, 2),
(3, 1, 3, 12, 50.00, 1),
(3, 8, 3, 12, 45.00, 2),
(4, 10, 4, 60, 0.00, 1),
(5, 9, 4, 15, 70.00, 1),
(6, 7, 3, 15, 120.00, 1),
(7, 2, 4, 10, 80.00, 1) ON CONFLICT DO NOTHING;

UPDATE Plano
SET valor_mensal = 74.90
WHERE nome_plano = 'Estudante UFC';

UPDATE Item_Treino
SET carga_kg = 65.00
WHERE id_treino = 1 AND id_exercicio = 1;

SELECT setval(pg_get_serial_sequence('plano', 'id_plano'), (SELECT MAX(id_plano) FROM Plano));
SELECT setval(pg_get_serial_sequence('aluno', 'id_aluno'), (SELECT MAX(id_aluno) FROM Aluno));
SELECT setval(pg_get_serial_sequence('instrutor', 'id_instrutor'), (SELECT MAX(id_instrutor) FROM Instrutor));
SELECT setval(pg_get_serial_sequence('avaliacao_fisica', 'id_avaliacao'), (SELECT MAX(id_avaliacao) FROM Avaliacao_Fisica));
SELECT setval(pg_get_serial_sequence('treino', 'id_treino'), (SELECT MAX(id_treino) FROM Treino));
SELECT setval(pg_get_serial_sequence('exercicio', 'id_exercicio'), (SELECT MAX(id_exercicio) FROM Exercicio));
