CREATE TYPE grupo_muscular AS ENUM (
    'Peito', 'Pernas', 'Costas', 'Ombros', 'Bíceps', 'Tríceps', 'Glúteos', 'Abdômen'
);

CREATE TABLE Plano (
    id_plano SERIAL PRIMARY KEY,
    nome_plano VARCHAR(50) NOT NULL UNIQUE,
    valor_mensal DECIMAL(10, 2) NOT NULL CHECK (valor_mensal > 0),
    duracao_meses INT NOT NULL CHECK (duracao_meses > 0)
);
CREATE TABLE Aluno (
    id_aluno SERIAL PRIMARY KEY,
    id_plano INT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(11) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefone VARCHAR(15) NOT NULL,
    data_nascimento DATE NOT NULL,
    CONSTRAINT fk_aluno_plano FOREIGN KEY (id_plano)
        REFERENCES Plano(id_plano) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Instrutor (
    id_instrutor SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cref VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefone VARCHAR(15) NOT NULL
);
CREATE TABLE Avaliacao_Fisica (
    id_avaliacao SERIAL PRIMARY KEY,
    id_aluno INT NOT NULL,
    id_instrutor INT NOT NULL,
    data_avaliacao DATE NOT NULL DEFAULT CURRENT_DATE,
    peso DECIMAL(5, 2) NOT NULL CHECK (peso > 0),
    altura DECIMAL(3, 2) NOT NULL CHECK (altura > 0),
    percentual_gordura DECIMAL(4, 2) NOT NULL CHECK (percentual_gordura BETWEEN 0 AND 100),
    CONSTRAINT fk_avaliacao_aluno FOREIGN KEY (id_aluno)
        REFERENCES Aluno(id_aluno) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_avaliacao_instrutor FOREIGN KEY (id_instrutor)
        REFERENCES Instrutor(id_instrutor) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Treino (
    id_treino SERIAL PRIMARY KEY,
    id_aluno INT NOT NULL,
    id_instrutor INT NOT NULL,
    objetivo VARCHAR(100) NOT NULL,
    data_criacao DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT fk_treino_aluno FOREIGN KEY (id_aluno)
        REFERENCES Aluno(id_aluno) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_treino_instrutor FOREIGN KEY (id_instrutor)
        REFERENCES Instrutor(id_instrutor) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Exercicio (
    id_exercicio SERIAL PRIMARY KEY,
    nome_exercicio VARCHAR(100) NOT NULL UNIQUE,
    grupo_muscular grupo_muscular NOT NULL
);
CREATE TABLE Item_Treino (
    id_treino INT NOT NULL,
    id_exercicio INT NOT NULL,
    series INT NOT NULL CHECK (series > 0),
    repeticoes INT NOT NULL CHECK (repeticoes > 0),
    carga_kg DECIMAL(5, 2) NOT NULL CHECK (carga_kg >= 0),
    ordem INT NOT NULL CHECK (ordem > 0),
    CONSTRAINT pk_item_treino PRIMARY KEY (id_treino, id_exercicio),
    CONSTRAINT fk_item_treino FOREIGN KEY (id_treino)
        REFERENCES Treino(id_treino) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_item_exercicio FOREIGN KEY (id_exercicio)
        REFERENCES Exercicio(id_exercicio) ON UPDATE CASCADE ON DELETE RESTRICT
);
