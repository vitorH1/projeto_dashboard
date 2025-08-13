# dashboard/models.py

from django.db import models
from datetime import timedelta
import holidays

class Protocolo(models.Model):
    protocolo = models.CharField(max_length=50, unique=True, db_index=True)
    dt_protocolo = models.DateField()
    data_prevista = models.DateField(null=True, blank=True)
    nome_apresentante = models.CharField(max_length=200)
    observacao = models.TextField(blank=True, default='')
    servico = models.CharField(max_length=200)
    dt_andamento = models.DateTimeField()
    cod_func = models.IntegerField()
    funcionario = models.CharField(max_length=100, db_index=True)
    encaminhado = models.CharField(max_length=100)
    prazo = models.PositiveIntegerField(default=5)

    def __str__(self):
        return f"Protocolo {self.protocolo} - {self.funcionario}"

    # INÍCIO DA MUDANÇA: Propriedade para calcular a data de exigência
    @property
    def data_exigencia(self):
        # Se não tivermos uma data de protocolo, não há o que calcular
        if not self.dt_protocolo:
            return None

        # Pega a lista de feriados nacionais do Brasil para o ano da data do protocolo
        br_holidays = holidays.Brazil(years=self.dt_protocolo.year)
        
        # Inicia a data de contagem e os dias úteis
        current_date = self.dt_protocolo
        days_added = 0
        
        # Loop até que tenhamos adicionado o número de dias úteis do prazo
        while days_added < self.prazo:
            # Avança um dia
            current_date += timedelta(days=1)
            # Verifica se o dia é um dia da semana (0-4) E não é um feriado
            if current_date.weekday() < 5 and current_date not in br_holidays:
                days_added += 1
        
        return current_date
    # FIM DA MUDANÇA

    class Meta:
        verbose_name = "Protocolo"
        verbose_name_plural = "Protocolos"
        ordering = ['-dt_protocolo', '-protocolo']
