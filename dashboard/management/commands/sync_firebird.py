# dashboard/management/commands/sync_firebird.py

import traceback
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import transaction
import firebird.driver as firebird_driver
from dashboard.models import Protocolo
from datetime import datetime

class Command(BaseCommand):
    help = 'Busca dados do Firebird e sincroniza com o banco de dados PostgreSQL local.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Iniciando a sincronização com o Firebird...'))

        # Versão Final: Combina a estrutura performática com a nova lógica de filtro do usuário.
        sql_query = """
        SELECT DISTINCT
            PR.NROORDEM AS PROTOCOLO,
            CAST(PR.DATAPROTOCOLO AS DATE) AS DT_PROTOCOLO,
            CAST(PE.DATAPREVISTA AS DATE) AS DATA_PREVISTA,
            PE.NOMEAPRESENTANTE,
            PE.OBSERVACAO,
            SA.SERVICO,
            A.DATA AS DT_ANDAMENTO,
            A.CHAVE_FUNCIONARIOS AS COD_FUNC,
            CASE (
                SELECT A2.CHAVE_FUNCIONARIOS_DESTINO
                FROM ANDAMENTOS A2
                WHERE A2.CHAVE_PROTOCOLOS = A.CHAVE_PROTOCOLOS AND A2.CHAVE_SERVICOS_ANDAMENTOS = 143
                ROWS 1
            )
                WHEN 19 THEN 'MARCIO' WHEN 20 THEN 'TATIANA' WHEN 30 THEN 'NELI' WHEN 40 THEN 'JOSE GENTIL'
                WHEN 41 THEN 'MARIANA' WHEN 48 THEN 'XMAYSA2' WHEN 63 THEN 'MAYSA' WHEN 69 THEN 'JOANA'
                WHEN 71 THEN 'NATALIA' WHEN 73 THEN 'CASSIO' WHEN 77 THEN 'SUSILEI' WHEN 89 THEN 'REGINA'
                WHEN 1000015 THEN 'ISABELA' WHEN 1000016 THEN 'JHORDANA' WHEN 1000024 THEN 'NAESSA'
                WHEN 1000026 THEN 'JESSICA' WHEN 1000039 THEN 'THAIS' WHEN 1000046 THEN 'MARIANA REZENDE'
                WHEN 1000057 THEN 'ASSINATURAEXIG' WHEN 1000061 THEN 'PAULO' WHEN 1000063 THEN 'PAULO'
                WHEN 1000065 THEN 'SETOR(BALCAO)' WHEN 1000066 THEN 'ENTREGUE' WHEN 1000070 THEN 'AGNALDO'
                WHEN 1000072 THEN 'LORENA' WHEN 1000073 THEN 'PATRICIA2' WHEN 1000099 THEN 'LAILA'
                WHEN 1000100 THEN 'ISABELLA' WHEN 1000102 THEN 'PEDRO' WHEN 1000110 THEN 'PAULO.MOURA'
                WHEN 1000113 THEN 'NEIA'
                ELSE 'ADMSISTEMA'
            END AS FUNCIONARIO,
            A.CHAVE_FUNCIONARIOS_DESTINO,
            CASE A.CHAVE_FUNCIONARIOS_DESTINO
                WHEN 19 THEN 'MARCIO' WHEN 20 THEN 'TATIANA' WHEN 30 THEN 'NELI' WHEN 40 THEN 'JOSE GENTIL'
                WHEN 41 THEN 'MARIANA' WHEN 48 THEN 'XMAYSA2' WHEN 63 THEN 'MAYSA' WHEN 69 THEN 'JOANA'
                WHEN 71 THEN 'NATALIA' WHEN 73 THEN 'CASSIO' WHEN 77 THEN 'SUSILEI' WHEN 89 THEN 'REGINA'
                WHEN 1000015 THEN 'ISABELA' WHEN 1000016 THEN 'JHORDANA' WHEN 1000024 THEN 'NAESSA'
                WHEN 1000026 THEN 'JESSICA' WHEN 1000039 THEN 'THAIS' WHEN 1000046 THEN 'MARIANA REZENDE'
                WHEN 1000057 THEN 'ASSINATURAEXIG' WHEN 1000061 THEN 'PAULO' WHEN 1000063 THEN 'PAULO'
                WHEN 1000065 THEN 'SETOR(BALCAO)' WHEN 1000066 THEN 'ENTREGUE' WHEN 1000070 THEN 'AGNALDO'
                WHEN 1000072 THEN 'LORENA' WHEN 1000073 THEN 'PATRICIA2' WHEN 1000099 THEN 'LAILA'
                WHEN 1000100 THEN 'ISABELLA' WHEN 1000102 THEN 'PEDRO' WHEN 1000110 THEN 'PAULO.MOURA'
                WHEN 1000113 THEN 'NEIA'
                ELSE 'ADMSISTEMA'
            END AS ENCAMINHADO
        FROM
            PROTOCOLOS PR
        INNER JOIN (
            SELECT
                CHAVE_PROTOCOLOS,
                MAX(DATA) AS MaxData
            FROM
                ANDAMENTOS
            WHERE
                DATA >= '2025-06-10' AND DATA <= CURRENT_DATE + 1
            GROUP BY
                CHAVE_PROTOCOLOS
        ) MaxDates ON PR.CHAVE_PROTOCOLOS = MaxDates.CHAVE_PROTOCOLOS
        INNER JOIN ANDAMENTOS A ON A.CHAVE_PROTOCOLOS = MaxDates.CHAVE_PROTOCOLOS AND A.DATA = MaxDates.MaxData
        LEFT JOIN PEDIDOS PE ON PE.CHAVE_PEDIDOS = PR.CHAVE_PEDIDOS
        LEFT JOIN SERVICOS_ANDAMENTOS SA ON A.CHAVE_SERVICOS_ANDAMENTOS = SA.CHAVE_SERVICOS_ANDAMENTOS
        WHERE
            A.CHAVE_SERVICOS_ANDAMENTOS IN (2, 6, 8, 9, 15, 16, 18, 19, 20, 22, 31, 67, 77, 84, 88, 90, 91, 113, 119, 130, 131, 134, 142, 143)
        ORDER BY
            PR.NROORDEM DESC
        """

        conn = None
        created_count = 0
        updated_count = 0

        try:
            # 1. Conecta ao Firebird usando as configurações do settings.py
            self.stdout.write('Conectando ao banco de dados Firebird...')
            fb_settings = settings.FIREBIRD_DB
            
            # Monta a string de conexão (DSN) no formato que a biblioteca espera
            dsn = f"{fb_settings['host']}/{fb_settings['port']}:{fb_settings['database']}"
            self.stdout.write(f"Usando DSN: {dsn}")

            # Conecta usando a DSN e os outros parâmetros
            conn = firebird_driver.connect(
                dsn,
                user=fb_settings['user'],
                password=fb_settings['password'],
                charset=fb_settings['charset']
            )
            cursor = conn.cursor()
            self.stdout.write(self.style.SUCCESS('Conexão com Firebird bem-sucedida!'))

            # 2. Executa a query e busca os dados
            self.stdout.write('Executando a query de busca de protocolos...')
            cursor.execute(sql_query)
            results = cursor.fetchall()
            self.stdout.write(f'{len(results)} registros encontrados no Firebird.')

            # 3. Salva os dados no PostgreSQL
            with transaction.atomic():
                for row in results:
                    (
                        protocolo, dt_protocolo, data_prevista, nome_apresentante,
                        observacao, servico, dt_andamento, cod_func,
                        funcionario, chave_func_destino, encaminhado
                    ) = row

                    # Se algum campo for None, transforma em string vazia para evitar erros
                    nome_apresentante = nome_apresentante or ''
                    observacao = observacao or ''
                    servico = servico or ''
                    funcionario = funcionario or ''
                    encaminhado = encaminhado or ''
                    
                    # Lógica 'update_or_create' para sincronizar os dados
                    obj, created = Protocolo.objects.update_or_create(
                        protocolo=protocolo,
                        defaults={
                            'dt_protocolo': dt_protocolo,
                            'data_prevista': data_prevista,
                            'nome_apresentante': nome_apresentante.strip(),
                            'observacao': observacao.strip(),
                            'servico': servico.strip(),
                            'dt_andamento': dt_andamento,
                            'cod_func': cod_func,
                            'funcionario': funcionario.strip(),
                            'encaminhado': encaminhado.strip(),
                        }
                    )
                    
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

            self.stdout.write(self.style.SUCCESS(
                f'Sincronização concluída! {created_count} registros criados, {updated_count} registros atualizados.'
            ))

        except firebird_driver.DatabaseError as e:
            self.stdout.write(self.style.ERROR(f'Erro de banco de dados Firebird: {e}'))
            self.stdout.write(self.style.ERROR(traceback.format_exc()))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ocorreu um erro inesperado: {e}'))
            self.stdout.write(self.style.ERROR(traceback.format_exc()))
        finally:
            # Garante que a conexão seja fechada, mesmo se ocorrer um erro
            if conn:
                conn.close()
                self.stdout.write(self.style.NOTICE('Conexão com Firebird fechada.'))
