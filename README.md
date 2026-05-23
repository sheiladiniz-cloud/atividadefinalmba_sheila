# MVP - Análise de Fraude Financeira com IA Generativa

Este projeto é um MVP simples para um hackathon de Ciência de Dados e IA Generativa.

O objetivo é analisar transações financeiras, identificar possíveis fraudes e usar IA para gerar insights automáticos e responder perguntas sobre os dados.

## Dataset usado

Online Payments Fraud Detection Dataset, disponível no Kaggle:
https://www.kaggle.com/datasets/rupakroy/online-payments-fraud-detection-dataset

Após baixar o dataset, coloque o arquivo CSV na pasta `data` com o nome:

```bash
data/onlinefraud.csv
```

Também é possível fazer upload do CSV diretamente pela interface do Streamlit.

## Estrutura do projeto

```bash
mvp_fraude_ia/
│-- app.py
│-- requirements.txt
│-- README.md
│-- .env
│-- .env.example
│-- .gitignore
│-- data/
│   └-- onlinefraud.csv
└-- utils/
```

## Como executar

1. Crie uma pasta para o projeto.
2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Configure sua chave da OpenAI:

Na raiz do projeto, existe um arquivo chamado `.env`. Abra esse arquivo e troque o texto de exemplo pela sua chave real:

```env
OPENAI_API_KEY=sua_api_key_aqui
```

Também existe um arquivo `.env.example`, que serve apenas como modelo.

Importante: não envie o arquivo `.env` para GitHub, pois ele contém uma chave privada.

4. Rode o projeto:

```bash
streamlit run app.py
```

## O que o MVP faz

- Carrega a base de dados;
- Mostra indicadores gerais;
- Exibe gráficos de transações e fraudes;
- Aplica uma regra simples para marcar transações suspeitas;
- Usa IA Generativa para gerar insights;
- Permite fazer perguntas sobre os dados;
- Gera um resumo executivo automático.

## Regra simples de suspeita

A regra usada no MVP é propositalmente simples:

- se a transação já estiver marcada como fraude na base, ela aparece como fraude confirmada;
- se a transação for do tipo TRANSFER ou CASH_OUT e tiver valor alto, ela aparece como suspeita por regra simples.

Essa regra é fácil de explicar em uma apresentação e pode ser melhorada futuramente com machine learning.

## Melhorias futuras

- Criar um modelo de machine learning mais robusto;
- Adicionar filtros por período e tipo de transação;
- Exportar relatórios em PDF direto pelo sistema;
- Criar autenticação de usuários;
- Salvar histórico das análises;
- Melhorar a explicação dos alertas de fraude.
