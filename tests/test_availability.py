from datetime import date

import pytest

from app.availability import gerar_disponibilidades_periodo
from app.planner import build_plan
from app.schemas import ActivityRead, DayAvailability, StudyPlanCreate


@pytest.fixture
def rotina_semanal():
    return {0: 120, 1: 120, 2: 60, 3: 60, 4: 90, 5: 180, 6: 180}


def test_excecao_preserva_rotina_semanal(rotina_semanal):
    segunda = date(2026, 12, 14)
    terca = date(2026, 12, 15)
    excecoes = {segunda: 0}

    disponibilidades = gerar_disponibilidades_periodo(
        segunda, terca, rotina_semanal, excecoes
    )

    assert disponibilidades[0].minutes == 0
    assert disponibilidades[1].minutes == 120
    assert rotina_semanal[0] == 120
    assert excecoes == {segunda: 0}


def test_excecao_vale_apenas_para_a_data_escolhida(rotina_semanal):
    segunda = date(2026, 12, 14)
    proxima_segunda = date(2026, 12, 21)
    dias = gerar_disponibilidades_periodo(
        segunda, proxima_segunda, rotina_semanal, {segunda: 0}
    )

    assert [dia.minutes for dia in dias] == [0, 120, 60, 60, 90, 180, 180, 120]
    assert dias[-1].date == proxima_segunda


def test_recalculo_de_um_dia_preserva_disponibilidade_anterior(rotina_semanal):
    hoje = date(2026, 12, 14)
    excecoes = {hoje: 90}
    anterior = gerar_disponibilidades_periodo(hoje, hoje, rotina_semanal, excecoes)
    excecoes[hoje] = 30
    atual = gerar_disponibilidades_periodo(hoje, hoje, rotina_semanal, excecoes)

    assert anterior == [DayAvailability(date=hoje, minutes=90)]
    assert atual == [DayAvailability(date=hoje, minutes=30)]


def test_comecar_na_terca_ignora_ajuste_da_segunda(rotina_semanal):
    segunda = date(2026, 12, 14)
    terca = date(2026, 12, 15)
    rotina_semanal[1] = 60
    excecoes = {segunda: 30}

    dias = gerar_disponibilidades_periodo(terca, terca, rotina_semanal, excecoes)

    assert dias == [DayAvailability(date=terca, minutes=60)]
    assert excecoes == {segunda: 30}


def test_planejador_move_video_para_o_primeiro_dia_disponivel(rotina_semanal):
    segunda = date(2026, 12, 14)
    terca = date(2026, 12, 15)
    dias = gerar_disponibilidades_periodo(segunda, terca, rotina_semanal, {segunda: 0})
    video = ActivityRead(
        id=1, title="SQL", subject="BD", kind="video",
        duration_minutes=30, position=1, completed=False,
    )
    pedido = StudyPlanCreate(objective="Estudar SQL", speed=2, availability=dias)

    plano = build_plan([video], pedido)

    assert [(dia.date, dia.planned_minutes) for dia in plano.days] == [
        (segunda, 0), (terca, 15)
    ]
    assert plano.days[0].items == []
    assert plano.days[1].items[0].activity_id == video.id


def test_rejeita_periodo_invertido(rotina_semanal):
    with pytest.raises(ValueError, match="data final"):
        gerar_disponibilidades_periodo(
            date(2026, 12, 15), date(2026, 12, 14), rotina_semanal, {}
        )


def test_rejeita_rotina_incompleta(rotina_semanal):
    hoje = date(2026, 12, 14)
    del rotina_semanal[6]
    with pytest.raises(ValueError, match="sete dias"):
        gerar_disponibilidades_periodo(hoje, hoje, rotina_semanal, {})


@pytest.mark.parametrize("minutos", [-1, 1441, float("nan"), True])
def test_valida_rotina_mesmo_quando_existe_excecao(rotina_semanal, minutos):
    hoje = date(2026, 12, 14)
    rotina_semanal[0] = minutos
    with pytest.raises(ValueError):
        gerar_disponibilidades_periodo(hoje, hoje, rotina_semanal, {hoje: 30})


def test_rejeita_excecao_invalida(rotina_semanal):
    hoje = date(2026, 12, 14)
    with pytest.raises(ValueError):
        gerar_disponibilidades_periodo(hoje, hoje, rotina_semanal, {hoje: -1})
