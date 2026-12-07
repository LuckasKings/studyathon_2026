[English](README.md) | **Português (BR)** | [Español](README.es.md)

# Study-a-thon 2026 (Time 03 Coração Gaudério)

**O Ponto Cego do Orçamento Cardíaco no SUS: Estamos Acompanhando os Pacientes Certos?**

Repositório oficial das entregas de código, análises estatísticas, figuras científicas, pôster, artigo e dashboard interativo desenvolvidos pelo **Time 03 Coração Gaudério** para a 1ª edição do **Study-a-thon 2026**.

**Dashboard online (em português por padrão, com seletor para inglês e espanhol):** https://studyathon-2026-coracao-gauderio.streamlit.app/

**Equipe:**
- Lucas Leonardo Ciaramella Reis (Economista, Análise de Dados e Farmacoeconomia)
- Ulisses Ricalde Dornelles da Silva (Educador Físico e Saúde Coletiva)
- Tales Ricalde Dornelles da Silva (Idealização e Produto)

---

## 1. Contexto, Hipóteses e Pergunta PECOT

Sob restrição orçamentária imposta pelo Teto de Gastos (Emenda Constitucional nº 95/2016) e pelo Novo Arcabouço Fiscal (Lei Complementar nº 200/2023), a gestão do Sistema Único de Saúde (SUS) precisa ir além de listas estáticas dos pacientes mais custosos do momento ("foto atual" do Top 5%).

Investigamos uma coorte longitudinal de **460.627 adultos** (18 a 100 anos) acompanhados entre 2022 e 2025 na base **Nexus Cardiometabólico**, cobrindo os 14 grupos CID-10 do desafio cardiovascular e cardiometabólico, com janela basal em 2022 a 2023 e janela prospectiva de desfecho em 2024 a 2025 (excluídos 6.348 óbitos na linha de base para prevenção de viés de tempo imortal e vazamento temporal).

**Hipóteses testadas:**
- **H1 (Transitoriedade e novos entrantes):** O grupo de altíssimo custo (Top 5%) sofre forte regressão à média entre biênios, de modo que a maior parcela do gasto cardiovascular futuro vem de novos entrantes incidentes, e não dos super-utilizadores históricos persistentes.
- **H2 (Sinal preventivo ambulatorial):** O acesso prévio a terapias cardioprotetoras no Componente Especializado da Assistência Farmacêutica (CEAF) e ao acompanhamento cardiológico ambulatorial associa-se a menor risco de transição crítica e menor mortalidade intra-hospitalar nos subgrupos homogêneos de Doença Isquêmica do Coração (`I20-I25`) e Insuficiência Cardíaca (`I50`).

**Estrutura PECOT:**
- **P (População):** Adultos com doenças cardiovasculares e cardiometabólicas na coorte longitudinal Nexus (2022 a 2025, `n = 460.627`).
- **E (Exposição):** Uso basal (2022 a 2023) de medicamentos cardioprotetores no CEAF, utilização frequente de Unidade de Pronto Atendimento (UPA, 3 ou mais visitas) e consulta prévia com cardiologista.
- **C (Comparação):** Pacientes sem exposição prévia ao CEAF ou com diferentes níveis de seguimento ambulatorial, comparados entre si e balanceados por *Overlap Weights* (ATO).
- **O (Desfecho):** Entrada ou permanência no Top 5% de custo cardiovascular (`I00-I99`), gasto total (SIH e SIA), utilização de UTI e óbito intra-hospitalar cardiovascular.
- **T (Tempo):** Linha de base em 2022 a 2023 e janela prospectiva de desfecho em 2024 a 2025.

---

## 2. Principais Achados

- **Concentração do gasto (`I00-I99`, 2024 a 2025):** O gasto cardiovascular estrito somou **R$ 921,90 milhões** (`82,18%` em internações no SIH deduplicado por `atendimento_id` e `17,82%` ambulatorial no SIA), com `43,72%` de zeros e mediana de R$ 22,00. O Top 5% concentrou **64,58%** do gasto total.
- **Regressão à média de 92,83% (H1 confirmada):** Apenas **7,17%** (`1.652` de `23.032`) dos super-utilizadores de 2022 a 2023 permaneceram no Top 5% em 2024 a 2025. O principal motor fiscal foram os **21.380 novos entrantes incidentes** (`Incidente_Novo_Top5`), que consumiram **R$ 550,40 milhões (`59,70%` do gasto total)**, com `79,83%` de internação em UTI, `9,72%` de mortalidade intra-hospitalar CV e apenas `9,30%` de acesso prévio ao CEAF (frente a `18,84%` no grupo estável).
- **Estratificação de risco:** A regressão logística com validação fora da amostra (`70/30`, `n = 437.595`) atingiu `AUC-ROC = 0,7059` e Escore de Brier de `0,0453`, com sinal protetor do CEAF basal (`OR = 0,5144`, `-2,46` pontos percentuais).
- **Econometria Two-Part e Farmacoeconomia (H2):** O modelo em duas partes validado pelo Teste de Park Modificado (`lambda = 1,8449`, família Gamma com ligação Log) e pelo Teste de Pregibon (`p = 2,09e-8`) mostrou que consulta prévia com cardiologista reduz em `21,9%` a intensidade condicional do gasto positivo (`exp(beta) = 0,7813`). No pareamento por *Overlap Weights* (`max SMD = 0,0000`), em `I20-I25` (`n = 93.580`) o Clopidogrel associou-se a `OR = 0,2259` para entrada no Top 5%, `OR = 0,3985` para óbito CV e economia de `-R$ 1.974,16`; em `I50` (`n = 53.416`), o Sacubitril/Valsartana associou-se a `OR = 0,7968` para Top 5%, `OR = 0,8256` para óbito CV e queda de `26,1%` no gasto hospitalar bruto (SIH).
- **Impacto orçamentário no SUS:** Reduções de `5%`, `10%` e `20%` na entrada incidente projetam economias líquidas bienais de **R$ 26,73 milhões**, **R$ 53,47 milhões** e **R$ 106,93 milhões** (`R$ 25.008,09` economizados por caso incidente evitado). Em `I20-I25`, o ponto de equilíbrio financeiro para busca ativa de usuários recorrentes de UPA sem CEAF atinge **R$ 54,03/paciente/mês** em 12 meses.
- **Proporcionalidade por UF e robustez estadual:** São Paulo lidera o gasto bruto (`R$ 310,14 milhões`, `40,21%` da amostra), mas ocupa o 19º lugar em gasto médio por paciente (`R$ 1.674,54`), apoiado pela maior cobertura basal de CEAF (`29,61%`), ao passo que estados com maior gasto proporcional têm baixa cobertura preventiva e alta dependência hospitalar (`SC`: `R$ 3.183,01/paciente`, `5,66%` CEAF vs. `CE`: `R$ 1.078,03/paciente`, `25,44%` CEAF em amostras de ~14,5 mil pacientes). Maior cobertura de CEAF correlacionou-se a menor mortalidade CV entre as 27 UFs (`Spearman rho = -0,3938`, `p = 0,0421`), e a proteção do CEAF manteve-se robusta ao incluir efeitos fixos para todas as 27 UFs (`OR = 0,5546`, `p < 0,0001`).

---

## 3. Entregas e Estrutura do Repositório

```text
studyathon_2026/
├── README.md                                        # Visão geral do projeto (inglês, padrão no GitHub)
├── README.pt-BR.md                                  # Visão geral do projeto (português BR)
├── README.es.md                                     # Visão geral do projeto (espanhol)
├── requirements.txt
├── .gitignore
├── dados/
│   └── deploy/                                      # Cubos agregados anônimos (< 2 MB) e metadados para o dashboard
│       ├── cubo_superutilizadores.parquet
│       ├── curva_anual_persistencia.parquet
│       ├── dicionario_variaveis.json
│       ├── pareto_distribuicao.parquet
│       ├── quantis_superutilizadores.parquet
│       └── resultados_estatisticos.json
├── docs/
│   ├── entrega_a_evidencia_picot.pdf                # Entrega A: Artigo científico completo em PDF
│   └── entrega_a_evidencia_picot.md                 # Fonte Markdown do artigo científico
├── reports/
│   ├── figures/                                     # Figuras científicas em alta resolução (300 DPI)
│   │   ├── fig1_pareto_transicao.png
│   │   ├── fig2_forest_plot_preditores.png
│   │   ├── fig3_farmacoeconomia_subgrupos.png
│   │   └── fig4_impacto_orcamentario_sus.png
│   ├── poster/
│   │   ├── gerar_poster.py                          # Script gerador do pôster A0 retrato
│   │   ├── poster_studyathon_2026_time03.pdf        # Entrega A: Pôster científico oficial em PDF
│   │   └── poster_studyathon_2026_time03.png        # Versão em imagem de alta resolução do pôster
│   └── slides/
│       └── apresentacao_studyathon_2026.md          # Roteiro da apresentação final
└── src/
    ├── ingestion/                                   # Construção da coorte longitudinal e prevenção de vieses
    │   ├── auditoria_base.py
    │   └── processar_coorte.py
    ├── analytics/                                   # Modelagem estatística, econometria, BIA e exportação PDF
    │   ├── analise_picot.py
    │   ├── exportar_entrega_a_pdf.py
    │   ├── resultados_estatisticos.json
    │   └── sensibilidade_uf_proporcionalidade.py
    └── dashboard/                                   # Entrega B: Painel interativo Streamlit + DuckDB + Plotly
        ├── app.py
        ├── gerar_cubo.py
        ├── i18n.py
        └── queries.py
```

---

## 4. Como Executar o Dashboard Localmente (Entrega B)

O dashboard interativo inicia em português por padrão (com alternância integrada para inglês e espanhol na barra lateral) e lê exclusivamente os cubos agregados anônimos em `dados/deploy/` com DuckDB, respondendo aos filtros em menos de 1 segundo e sem exigir os arquivos brutos originais.

1. Crie e ative um ambiente virtual Python (`3.11+` recomendado):
   ```bash
   python -m venv .venv
   ```
   No Windows (PowerShell):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   No Linux/macOS:
   ```bash
   source .venv/bin/activate
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicie o servidor Streamlit:
   ```bash
   streamlit run src/dashboard/app.py
   ```
4. Acesse no navegador o endereço `http://localhost:8501`.

---

## 5. Governança de Dados, Privacidade e Citação Obrigatória

- **Privacidade e não redistribuição de microdados:** Nenhum microdado individual ou arquivo bruto/intermediário da base Nexus (`dados/raw/` e `dados/processed/`) é versionado neste repositório, em conformidade com a LGPD e com os termos do desafio. Apenas código-fonte, resultados estatísticos agregados, figuras e os documentos oficiais de entrega estão presentes.
- **Citação obrigatória da base Nexus Cardiometabólico:**
  Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391.
