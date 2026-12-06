from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

GrupoMuscular = Literal[
    "Peito",
    "Pernas",
    "Costas",
    "Ombros",
    "Bíceps",
    "Tríceps",
    "Glúteos",
    "Abdômen",
]


class DTO(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        extra="forbid",
    )


class PlanoCreate(DTO):
    nome_plano: str = Field(min_length=1, max_length=50)
    valor_mensal: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    duracao_meses: int = Field(gt=0)


class PlanoUpdate(DTO):
    nome_plano: str | None = Field(default=None, min_length=1, max_length=50)
    valor_mensal: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    duracao_meses: int | None = Field(default=None, gt=0)


class PlanoResponse(DTO):
    id_plano: int
    nome_plano: str
    valor_mensal: Decimal
    duracao_meses: int


class AlunoCreate(DTO):
    id_plano: int = Field(gt=0)
    nome: str = Field(min_length=1, max_length=100)
    cpf: str = Field(pattern=r"^[0-9]{11}$")
    email: str = Field(min_length=3, max_length=100)
    telefone: str = Field(min_length=1, max_length=15)
    data_nascimento: date


class AlunoUpdate(DTO):
    id_plano: int | None = Field(default=None, gt=0)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    cpf: str | None = Field(default=None, pattern=r"^[0-9]{11}$")
    email: str | None = Field(default=None, min_length=3, max_length=100)
    telefone: str | None = Field(default=None, min_length=1, max_length=15)
    data_nascimento: date | None = None


class AlunoResponse(DTO):
    id_aluno: int
    id_plano: int
    nome: str
    cpf: str
    email: str
    telefone: str
    data_nascimento: date


class InstrutorCreate(DTO):
    nome: str = Field(min_length=1, max_length=100)
    cref: str = Field(min_length=1, max_length=20)
    email: str = Field(min_length=3, max_length=100)
    telefone: str = Field(min_length=1, max_length=15)


class InstrutorUpdate(DTO):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    cref: str | None = Field(default=None, min_length=1, max_length=20)
    email: str | None = Field(default=None, min_length=3, max_length=100)
    telefone: str | None = Field(default=None, min_length=1, max_length=15)


class InstrutorResponse(DTO):
    id_instrutor: int
    nome: str
    cref: str
    email: str
    telefone: str


class AvaliacaoFisicaCreate(DTO):
    id_aluno: int = Field(gt=0)
    id_instrutor: int = Field(gt=0)
    data_avaliacao: date | None = None
    peso: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    altura: Decimal = Field(gt=0, max_digits=3, decimal_places=2)
    percentual_gordura: Decimal = Field(ge=0, le=Decimal("99.99"), max_digits=4, decimal_places=2)


class AvaliacaoFisicaUpdate(DTO):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    data_avaliacao: date | None = None
    peso: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    altura: Decimal | None = Field(default=None, gt=0, max_digits=3, decimal_places=2)
    percentual_gordura: Decimal | None = Field(
        default=None,
        ge=0,
        le=Decimal("99.99"),
        max_digits=4,
        decimal_places=2,
    )


class AvaliacaoFisicaResponse(DTO):
    id_avaliacao: int
    id_aluno: int
    id_instrutor: int
    data_avaliacao: date
    peso: Decimal
    altura: Decimal
    percentual_gordura: Decimal


class TreinoCreate(DTO):
    id_aluno: int = Field(gt=0)
    id_instrutor: int = Field(gt=0)
    objetivo: str = Field(min_length=1, max_length=100)
    data_criacao: date | None = None


class TreinoUpdate(DTO):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    objetivo: str | None = Field(default=None, min_length=1, max_length=100)
    data_criacao: date | None = None


class TreinoResponse(DTO):
    id_treino: int
    id_aluno: int
    id_instrutor: int
    objetivo: str
    data_criacao: date


class ExercicioCreate(DTO):
    nome_exercicio: str = Field(min_length=1, max_length=100)
    grupo_muscular: GrupoMuscular


class ExercicioUpdate(DTO):
    nome_exercicio: str | None = Field(default=None, min_length=1, max_length=100)
    grupo_muscular: GrupoMuscular | None = None


class ExercicioResponse(DTO):
    id_exercicio: int
    nome_exercicio: str
    grupo_muscular: GrupoMuscular


class ItemTreinoBase(DTO):
    id_exercicio: int = Field(gt=0)
    series: int = Field(gt=0)
    repeticoes: int = Field(gt=0)
    carga_kg: Decimal = Field(ge=0, max_digits=5, decimal_places=2)
    ordem: int = Field(gt=0)


class ItemTreinoCreate(ItemTreinoBase):
    id_treino: int = Field(gt=0)


class ItemTreinoUpdate(DTO):
    series: int | None = Field(default=None, gt=0)
    repeticoes: int | None = Field(default=None, gt=0)
    carga_kg: Decimal | None = Field(default=None, ge=0, max_digits=5, decimal_places=2)
    ordem: int | None = Field(default=None, gt=0)


class ItemTreinoResponse(DTO):
    id_treino: int
    id_exercicio: int
    series: int
    repeticoes: int
    carga_kg: Decimal
    ordem: int
