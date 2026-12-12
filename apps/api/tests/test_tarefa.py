from dataclasses import replace

from planejamento.dominio.tarefa import Avanco, Situacao, Tarefa, calcular_avanco


def test_avanco_conta_concluidas_sobre_o_total():
    a_fazer = Tarefa(objetivo_id=1, titulo="Divulgar a feira", prazo=None)
    concluida = replace(a_fazer, situacao=Situacao.CONCLUIDA)

    assert calcular_avanco([a_fazer, concluida, a_fazer]) == Avanco(concluidas=1, total=3)


def test_avanco_sem_tarefas():
    assert calcular_avanco([]) == Avanco(concluidas=0, total=0)
