import psycopg


class ErroDominio(Exception):
    pass


class RegistroNaoEncontrado(ErroDominio):
    pass


class ConflitoDados(ErroDominio):
    pass


class RegraNegocioViolada(ErroDominio):
    pass


class ErroIntegridadeBanco(ErroDominio):
    pass


_TABELAS = {
    "plano": "plano",
    "aluno": "aluno",
    "instrutor": "instrutor",
    "avaliacao_fisica": "avaliação física",
    "treino": "treino",
    "exercicio": "exercício",
    "item_treino": "item de treino",
}

_COLUNAS = {
    "nome_plano": "nome do plano",
    "valor_mensal": "valor mensal",
    "duracao_meses": "duração em meses",
    "id_plano": "plano",
    "nome": "nome",
    "cpf": "CPF",
    "email": "e-mail",
    "telefone": "telefone",
    "data_nascimento": "data de nascimento",
    "cref": "CREF",
    "id_aluno": "aluno",
    "id_instrutor": "instrutor",
    "data_avaliacao": "data da avaliação",
    "peso": "peso",
    "altura": "altura",
    "percentual_gordura": "percentual de gordura",
    "objetivo": "objetivo",
    "data_criacao": "data de criação",
    "nome_exercicio": "nome do exercício",
    "grupo_muscular": "grupo muscular",
    "id_treino": "treino",
    "id_exercicio": "exercício",
    "series": "séries",
    "repeticoes": "repetições",
    "carga_kg": "carga em kg",
    "ordem": "ordem",
}

_UNICOS = {
    "plano_nome_plano_key": "Já existe um plano com esse nome.",
    "aluno_cpf_key": "Já existe um aluno com esse CPF.",
    "aluno_email_key": "Já existe um aluno com esse e-mail.",
    "instrutor_cref_key": "Já existe um instrutor com esse CREF.",
    "instrutor_email_key": "Já existe um instrutor com esse e-mail.",
    "exercicio_nome_exercicio_key": "Já existe um exercício com esse nome.",
}

_CHAVES_ESTRANGEIRAS = {
    "fk_aluno_plano": "O plano informado não existe ou ainda está vinculado a alunos.",
    "fk_avaliacao_aluno": "O aluno informado na avaliação não existe ou possui avaliações vinculadas.",
    "fk_avaliacao_instrutor": "O instrutor informado na avaliação não existe ou possui avaliações vinculadas.",
    "fk_treino_aluno": "O aluno informado no treino não existe ou possui treinos vinculados.",
    "fk_treino_instrutor": "O instrutor informado no treino não existe ou possui treinos vinculados.",
    "fk_item_treino": "O treino informado no item não existe ou possui itens vinculados.",
    "fk_item_exercicio": "O exercício informado no item não existe ou possui itens vinculados.",
}

_CHECKS = {
    "plano_valor_mensal_check": "O valor mensal do plano deve ser maior que zero.",
    "plano_duracao_meses_check": "A duração do plano deve ser maior que zero.",
    "avaliacao_fisica_peso_check": "O peso da avaliação deve ser maior que zero.",
    "avaliacao_fisica_altura_check": "A altura da avaliação deve ser maior que zero.",
    "avaliacao_fisica_percentual_gordura_check": "O percentual de gordura deve estar entre 0 e 100.",
    "item_treino_series_check": "O número de séries deve ser maior que zero.",
    "item_treino_repeticoes_check": "O número de repetições deve ser maior que zero.",
    "item_treino_carga_kg_check": "A carga deve ser maior ou igual a zero.",
    "item_treino_ordem_check": "A ordem do exercício deve ser maior que zero.",
}


def traduzir_erro_psycopg(erro: psycopg.Error) -> ErroDominio:
    diagnostico = getattr(erro, "diag", None)
    constraint_name = getattr(diagnostico, "constraint_name", None)
    column_name = getattr(diagnostico, "column_name", None)
    table_name = getattr(diagnostico, "table_name", None)
    tabela = _TABELAS.get(table_name, "registro")

    if isinstance(erro, psycopg.errors.UniqueViolation):
        if constraint_name == "pk_item_treino":
            return ConflitoDados("Este exercício já foi adicionado a esse treino.")
        if constraint_name in _UNICOS:
            return ConflitoDados(_UNICOS[constraint_name])
        coluna = _COLUNAS.get(column_name)
        if coluna:
            return ConflitoDados(f"Já existe um {tabela} com esse(a) {coluna}.")
        return ConflitoDados("Já existe um registro com esses dados.")

    if isinstance(erro, psycopg.errors.ForeignKeyViolation):
        if constraint_name in _CHAVES_ESTRANGEIRAS:
            return RegraNegocioViolada(_CHAVES_ESTRANGEIRAS[constraint_name])
        coluna = _COLUNAS.get(column_name)
        detalhe = f" ({coluna})" if coluna else ""
        return RegraNegocioViolada(
            f"A referência{detalhe} é inválida ou o registro ainda está vinculado a {tabela}."
        )

    if isinstance(erro, psycopg.errors.CheckViolation):
        if constraint_name in _CHECKS:
            return RegraNegocioViolada(_CHECKS[constraint_name])
        coluna = _COLUNAS.get(column_name)
        detalhe = f" ({coluna})" if coluna else ""
        return RegraNegocioViolada(f"Um valor informado viola uma regra de {tabela}{detalhe}.")

    if isinstance(erro, psycopg.errors.NotNullViolation):
        coluna = _COLUNAS.get(column_name, column_name)
        if coluna:
            return RegraNegocioViolada(f"O campo {coluna} de {tabela} é obrigatório.")
        return RegraNegocioViolada(f"Um campo obrigatório de {tabela} não foi informado.")

    return ErroIntegridadeBanco("O banco de dados rejeitou a operação por uma regra de integridade.")
