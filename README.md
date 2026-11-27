# Survey: uso de métricas no desenvolvimento de software

Trabalho final de Medição e Experimentação em Engenharia de Software (PUC Minas, 2º/2026).
Dashboard da Parte 2, que lê a exportação bruta do Google Forms.

## Como rodar

1. Exporte as respostas do Forms em CSV e salve como `data/respostas.csv`.
2. Instale as dependências e abra o dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Testes da limpeza e das estatísticas: `pytest`.

## Arquivos

- `analise.py`: leitura, limpeza (descartes na ordem do protocolo) e estatísticas.
- `app.py`: dashboard com as abas Amostra, QP1, QP2 e Metodologia e desvios.
- `test_analise.py`: testes.

Os arquivos `.csv` não vão para o GitHub: pelo protocolo, os dados brutos ficam só com o grupo.
