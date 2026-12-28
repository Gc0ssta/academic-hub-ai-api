"""Disponibilidade diária a partir da rotina semanal e de ajustes por data."""

from datetime import date, timedelta

from pydantic import ConfigDict, validate_call

from app.schemas import DailyMinutes, DayAvailability


@validate_call(config=ConfigDict(strict=True))
def gerar_disponibilidades_periodo(
    data_inicio: date,
    data_fim: date,
    rotina_semanal: dict[int, DailyMinutes],
    excecoes: dict[date, DailyMinutes],
) -> list[DayAvailability]:
    """Inclui as duas datas e preserva a rotina de segunda (0) a domingo (6)."""
    if data_fim < data_inicio:
        raise ValueError("A data final não pode ser anterior à data inicial.")
    if set(rotina_semanal) != set(range(7)):
        raise ValueError("A rotina deve informar os sete dias da semana, de 0 a 6.")

    disponibilidades = []
    quantidade_dias = (data_fim - data_inicio).days + 1
    for deslocamento in range(quantidade_dias):
        dia = data_inicio + timedelta(days=deslocamento)
        if dia in excecoes:
            minutos_disponiveis = excecoes[dia]
        else:
            minutos_disponiveis = rotina_semanal[dia.weekday()]

        disponibilidade = DayAvailability(date=dia, minutes=minutos_disponiveis)
        disponibilidades.append(disponibilidade)

    return disponibilidades
