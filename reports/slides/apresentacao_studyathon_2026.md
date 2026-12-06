# Apresentação Final à Banca: Study-a-thon 2026 (Time 03 Coração Gaudério)

**Data da apresentação:** Terça-feira, `08/12/2026`, às `19h` (banca online de Doutores e Pós-doutores em Cardiologia, Endocrinologia, Saúde Pública, Epidemiologia e Inteligência Artificial)  
**Formato:** 9 slides objetivos (~5 minutos de pitch + demonstração ao vivo do Dashboard em `< 1s` + sessão de Q&A)

---

## Slide 1: Título, Problema Clínico e Equipe Humana

**Título:** Dinâmica Longitudinal de Super-Utilizadores Cardiovasculares e Lacuna Farmacoterapêutica no SUS: Evidências de Mundo Real da Coorte Nexus (2022 a 2025)

**O Problema Prático do SUS (Contexto Fiscal e Hipóteses):**
- Sob pressão orçamentária iniciada pela Emenda Constitucional (EC) n. 95/2016 (Teto de Gastos; Castro et al., 2019; Funcia, 2019; Massuda et al., 2018) e mantida sob regras da Lei Complementar (LC) n. 200/2023 (Novo Arcabouço Fiscal), doenças cardiovasculares lideram morbimortalidade e custos de média e alta complexidade no Sistema Único de Saúde (SUS).
- Programas de gestão de casos costumam olhar apenas a "foto" atual do Top 5% egresso de internações extremas (*hotspotting*), motivando duas hipóteses centrais: **H1** (transitoriedade/regressão à média dos super-utilizadores basais, com novos entrantes incidentes dominando o gasto futuro) e **H2** (efeito protetor/sinal de acesso a terapias cardioprotetoras do CEAF em `I20-I25` e `I50`).

**Time 03 Coração Gaudério (3 Integrantes Humanos e Competências Complementares):**
- **Lucas Leonardo Ciaramella Reis** (Economista: Economia da Saúde [HEOR], ingestão Departamento de Informática do SUS [DATASUS] em `DuckDB`/`Parquet`, modelagem econométrica anti-*leakage* e arquitetura do Dashboard).
- **Ulisses Ricalde Dornelles da Silva** (Educador Físico, Especialista em Saúde da Criança: leitura assistencial e epidemiológica, formulação clínica do problema, saúde coletiva e implicações para pacientes e SUS).
- **Tales Ricalde Dornelles da Silva** (Profissional Liberal: idealização e produto, enquadramento do desafio, clareza executiva do Dashboard, narrativa e *pitch*).

---

## Slide 2: Tópico 1 da Entrega A - Pergunta de Pesquisa (PECOT) e Escopo Oficial

**Pergunta Estruturada em PECOT:**
Em adultos ativos e vivos na coorte Nexus Cardiometabólico ao final de 2023 (`n = 460.627`), qual a taxa de persistência versus regressão à média entre os super-utilizadores cardiovasculares (Top 5% do gasto em `I00-I99`, hipótese **H1**), quais fatores clínicos, assistenciais e farmacológicos de linha de base (`2022 a 2023`) distinguem super-utilizadores persistentes e novos entrantes incidentes dos pacientes estáveis, e qual o impacto da lacuna de acesso a terapias cardioprotetoras no Componente Especializado da Assistência Farmacêutica (CEAF, `sia_am`) dentro dos subgrupos homogêneos de Doença Isquêmica (`I20-I25`) e Insuficiência Cardíaca (`I50`, hipótese **H2**) sobre gastos longitudinais e mortalidade intra-hospitalar em `2024 a 2025`?

| Elemento PECOT | Definição Operacional |
| :--- | :--- |
| **P (População)** | `460.627` adultos (>= 18 anos) ativos em `2022-2023` e vivos em `31/12/2023` (exclusão de `6.348` óbitos basais). Escopo nos 14 grupos da Classificação Internacional de Doenças, 10ª revisão (CID-10): `E10-E14`, `E65-E68`, `K76.0`, `K75.8`, `E28.2`, `I00-I99` (e `N18` como comorbidade/sensibilidade). |
| **E (Exposição)** | Fatores basais estritos (`2022-2023`): Clopidogrel, Atorvastatina, Sacubitril/Valsartana e Dapagliflozina no CEAF, uso frequente de Unidade de Pronto Atendimento (UPA >= 3 visitas), cardiologista, ecocardiograma e equidade. |
| **C (Comparação)** | Quatro trajetórias (`Persistente_Top5`, `Incidente_Novo_Top5`, `Transitorio_Saiu`, `Estavel_Baixo_Custo`) e expostos vs. não expostos no CEAF dentro de `I20-I25` (`n = 93.580`) e `I50` (`n = 53.416`). |
| **O (Desfechos)** | Entrada/permanência no Top 5%, gasto cardiovascular longitudinal em reais (SIH + SIA) e óbito intra-hospitalar CV em `2024 a 2025`. |
| **T (Tempo)** | Janela basal (`2022-2023`) estritamente separada do seguimento (`2024-2025`) por data de admissão (`dt_atend`), além de painel anual `2022 a 2025`. |

---

## Slide 3: Tópico 2 da Entrega A - Bases de Dados, Higiene e Rigor Econométrico

**Base e Conformidade:**
- **Nexus Cardiometabólico** (DATASUS / Precision Data, `2022 a 2025`; `49.942.292` eventos; *Oliveira et al., Pharmacoepidemiol Drug Saf. 2026;35(6):e70391*), seguindo diretrizes *REporting of studies Conducted using Observational Routinely-collected health Data* (RECORD/STROBE) e *International Society for Pharmacoeconomics and Outcomes Research* (ISPOR), com total conformidade à Lei Geral de Proteção de Dados (LGPD, sem `cep` e sem identificação individual).
- **Higiene Anti-Vazamento e Anti-Viés:**
  - Deduplicação do Sistema de Informações Hospitalares (`sih_sp`) por `atendimento_id` (média `21,67` atos/AIH; evita superestimação de `37,83x` no gasto e `35,16x` nos óbitos).
  - Guarda programática com `67` verificações via `assert` impedindo qualquer variável `out_*` ou pós-admissão como preditora.
  - Exclusão de `6.348` óbitos intra-hospitalares basais contra viés de tempo imortal (*immortal time bias*).

**Arquitetura Econométrica (erros-padrão agrupados por 27 Unidades da Federação [UF]):**
1. **Logit Multinomial (`n = 460.627`):** Pseudo-R2 de McFadden = `0,3497`; Efeitos Marginais Médios (AME) via Método Delta; suavização *Empirical Bayes* por UF.
2. **Logit Binário (`n = 437.595`):** Validação estratificada fora da amostra `70/30` (**AUC-ROC = 0,7059**; **Brier = 0,045316**).
3. **Modelo em Duas Partes (*Two-Part Model*):** Logit (`P > 0`) + Modelo Linear Generalizado (GLM) selecionado pelo **Teste de Park Modificado** (`lambda = 1,8449`, EP = `0,0540` -> família Gama logarítmica, rejeitando Poisson e Gaussiana Inversa) e **Teste de Pregibon**, com *G-computation* (Krinsky-Robb).
4. **Subgrupos `I20-I25` e `I50`:** Regressão multivariada, Ponderação pelo Inverso da Probabilidade de Tratamento (IPTW) P1-P99 e Pesos de Sobreposição (*Overlap Weights* [ATO], `max SMD = 0,0000`), além das sensibilidades `S1 a S6`.

---

## Slide 4: Tópico 3 da Entrega A - Principais Achados: Pareto e O Motor Oculto dos Incidentes

*(Inserir visualmente: `reports/figures/fig1_pareto_transicao.png`)*

1. **Concentração Extrema em 2024 a 2025:** Gasto CV de **R$ 921,90 milhões** (`82,18%` hospitalar; `43,72%` zeros; mediana R$ 22,00; IIQ R$ 791,59; assimetria `+7,06`), com Top 5% concentrando **64,58%** do total bienal (`59,70%` dos incidentes + `4,88%` dos persistentes via `NTILE(20)`; `64,59%` via `NTILE(100)` no cubo do painel; e `76,14%` a `83,62%` nos anos individuais).
2. **Regressão à Média de 92,83%:** Dos `23.032` super-utilizadores basais (corte R$ 8.713,78), apenas **1.652 (7,17%)** permaneceram no Top 5% (`Persistente_Top5`: gasto médio R$ 27.227,48; óbito CV `15,92%`). Nos 4 anos (`2022 a 2025`), apenas **165 pacientes (0,036%)** mantiveram-se no Top 5% continuamente.
3. **Os Novos Entrantes Dominam o Gasto Futuro (`Incidente_Novo_Top5`, `n = 21.380`):**
   - Responderam por **92,83%** do Top 5% de 2024 a 2025 e **R$ 550,40 milhões (59,70% de todo o gasto CV)**, com `97,21%` hospitalar, **79,83% de passagem por Unidade de Terapia Intensiva (UTI)** e **9,72% de mortalidade intra-hospitalar CV**.
   - Vinham de gasto basal mediano de R$ 0,00 e tinham a **menor cobertura basal no CEAF (`9,30%` vs. `18,84%` nos estáveis)**.
4. **Comparação Quantitativa com a Literatura:**
   - Em sistemas com Atenção Primária à Saúde (APS) estruturada, o Top 5% concentra cerca de **55%** do gasto com persistência de **24% a 48%** (Wammes et al., 2018), e programas pós-alta exibem queda de **~38 pp** por regressão à média (Finkelstein et al., 2020).
   - Nesta coorte hospitalocêntrica sem APS (em diálogo com a Estatística Cardiovascular Brasil 2023; Oliveira et al., *Arq Bras Cardiol*, 2024), a concentração sobe para **64,58%** com persistência de apenas **7,17%**.

---

## Slide 5: Tópico 3 da Entrega A - Preditores Basais, Farmacoeconomia e Impacto Orçamentário

*(Inserir visualmente: `reports/figures/fig2_forest_plot_preditores.png` e `reports/figures/fig3_farmacoeconomia_subgrupos.png`)*

- **Preditores de Entrada Incidente (`AUC-ROC = 0,7059`, gradiente de 13x entre D1 e D10):**
  - Risco aumentado: `I20-I25` (`OR = 2,19`), `I70-I79` (`OR = 2,10`), sexo masculino (`OR = 1,73`), Região Sul (`OR = 1,42`), `I50` (`OR = 1,38`), ecocardiograma prévio (`OR = 1,37`), Doença Renal Crônica/Diálise (`OR = 1,27`), raça parda (`OR = 1,16`) e UPA >= 3x (`OR = 1,10`).
  - Fator protetor: CEAF cardioprotetor basal reduziu a chance pela metade (**OR = 0,5144**; IC 95%: 0,4668 a 0,5669; **-2,46 pp**).
  - *Two-Part Model:* consulta prévia com cardiologista elevou o contato ambulatorial (Parte 1 `OR = 1,5936`), mas reduziu em `21,9%` a intensidade do gasto (`exp(beta) = 0,7813`).
- **Farmacoeconomia Estratificada (Overlap Weights ATO, `max SMD = 0,0000`):**
  - `I20-I25` (`n = 93.580`): **Clopidogrel** reduziu entrada Top 5% (`OR = 0,2259`), óbito CV (`OR = 0,3985`) e gasto (`-R$ 1.974,16`); **Atorvastatina** reduziu entrada Top 5% (`OR = 0,8792`).
  - `I50` (`n = 53.416`): **Sacubitril/Valsartana** reduziu entrada Top 5% (`OR = 0,7968`), óbito CV (`OR = 0,8256`) e gasto hospitalar SIH bruto (`-26,1%`), com `+R$ 2.280,30` totais por faturamento ambulatorial direto (`vl_apres > 0`). **Dapagliflozina** apresentou violação estrutural de positividade (`0/49.193` sem diabetes em `2022-2023`; nula no suporte comum `IC + DM2`, `n = 4.223`).
- **Proporcionalidade por UF e Efeitos Fixos (27 UFs):**
  - A proteção do CEAF manteve-se robusta ao incluir efeitos fixos para todas as 27 UFs (**OR = 0,5546**, `p < 0,0001`), e maior cobertura de CEAF correlacionou-se a menor mortalidade CV estadual (**Spearman rho = -0,3938**, `p = 0,0421`).
  - **SP** concentra o maior gasto bruto (**R$ 310,14M**, `40,21%` da amostra), mas é apenas o 19º em gasto médio por paciente (**R$ 1.674,54**) com a maior cobertura basal de CEAF (**29,61%**). Em contraste, estados proporcionais mais gastadores têm baixa cobertura preventiva e alta dependência hospitalar SIH: **SC** (`n = 14.500`, **R$ 3.183,01/pac**, `5,66%` CEAF, `88,75%` SIH) frente ao **CE** com amostra equivalente (`n = 14.527`, **R$ 1.078,03/pac**, `25,44%` CEAF), além de **PE** (**R$ 3.090,91/pac**, `3,37%` CEAF) e **RN** (**R$ 3.259,07/pac**, `8,09%` CEAF).
- **Simulação de Impacto Orçamentário (`S6` - BIA e Robustez `S1 a S5`):** Reduções de **5%, 10% e 20%** na entrada incidente projetam economias líquidas bienais de **R$ 26,73M**, **R$ 53,47M** e **R$ 106,93M** (`R$ 25.008,09` por caso evitado). Regressão à média e proteção do CEAF confirmadas em S1 (`-R$ 21,18/mes vivo`), S2 (`93,95%`), S3 (`91,99%`), S4a (`93,33%`) e S4b (`-R$ 511,07`).

---

## Slide 6: Tópico 4 da Entrega A - Limitações Reconhecidas da Base Nexus

1. **Ausência do Sistema de Informações sobre Mortalidade (SIM):** `morte` mede apenas óbito intra-hospitalar em AIH pareada; perda de seguimento 3x maior no Top 5% basal (`10,46%` vs `3,41%`). *Mitigação:* S2 (sobreviventes: `93,95%` regressão) e S3 (rastreáveis: `91,99%`) descartaram artefato por censura.
2. **Ausência de Atenção Primária (APS / SISAB) e Farmácia Popular:** base reúne SIA de alta complexidade + SIH; estatinas básicas e anti-hipertensivos da UBS não são capturados.
3. **Fronteiras do Pareamento Determinístico (`alpha = 40`, Oliveira et al., 2026):** retenção de `6,3%` das AIHs do SIH, atrito etário de `39,2%` em 65+ anos, exclusão de pacientes sem CEP único estável e concentração de `40,21%` da coorte em São Paulo (com variação amostral relevante entre UFs, mitigada por leitura proporcional por paciente e efeitos fixos para todas as 27 UFs).
4. **Limites Clínicos e Contábeis dos Registros Administrativos:** `cidsec` nulo/`'0000'`, ausência de fração de ejeção/NYHA, `vl_apres = 0` em fármacos Grupo 1A (compensado pela sensibilidade externa BPS/CONITEC de R$ 73,96M a R$ 184,90M em 2024-2025), Índice de Massa Corporal (IMC) restrito a `sia_am` (`MNAR`, S5) e subnotificação de raça/cor no Norte/Nordeste.

---

## Slide 7: Entrega B - Demonstração ao Vivo em Tempo Real do Dashboard

**Roteiro de Navegação ao Vivo (`< 1s` por consulta via DuckDB + cubo de `1,69 MB` em `dados/deploy/`):**
1. **Visão Nacional (`Geral Cardiovascular I00-I99`):** Mostrar os 4 KPIs no topo (`460.627` pacientes, `7,2%` persistência / `92,8%` regressão, `R$ 921,9 mi`, `1,49%` mortalidade CV), a Curva de Pareto (`64,6%` no Top 5%) e as 4 trajetórias destacando os `21.380` incidentes (`59,7%` do gasto).
2. **Filtro Clínico em Tempo Real (`Doenca Isquemica I20-I25`):** Clicar no rádio superior para recalcular instantaneamente (`146.379` pacientes, `6,95%` persistência, `R$ 401,8 mi`, `2,36%` óbito CV) e demonstrar o filtro lateral (`Regiao Sul` ou `Sexo Masculino`).
3. **Seção 3 (`Equidade e CEAF`) e Seção 4 (`Simulador Interativo SUS`):** Selecionar `Alto risco: UPA frequente (>= 3) sem CEAF` (`11.006` pacientes em `I20-I25`), ajustar redução para `20%` e `12` meses, exibindo `300` casos evitados, `528` internações evitáveis e ponto de equilíbrio de **R$ 54,03/paciente/mês**.
4. **Transparência Metodológica:** Abrir brevemente as seções `5. Evidencia Econometrica` e `6. Glossario e Limitacoes`.

---

## Slide 8: Tópico 5 da Entrega A - Implicações para Pacientes, Serviços e SUS

- **Pacientes e Equipes Assistenciais:**
  - `59,70%` do gasto extremo futuro nasce em pacientes fora do radar hospitalar prévio (mediana basal R$ 0,00), que chegam à UTI (`79,83%`) com alta letalidade (`9,72%`).
  - Reforça o acompanhamento ambulatorial precoce em `I20-I25`, `I70-I79` e `I50` e a abertura ágil de APAC no CEAF após diagnóstico ou alta, sempre sob decisão clínica do médico assistente.
- **Serviços de Saúde e Gestores do SUS:**
  - Substituir listas reativas de egressos de alto custo (que atingem `< 5%` do gasto futuro devido à regressão de `92,83%`) por busca ativa estratificada (`AUC-ROC = 0,7059`) focada em usuários recorrentes de UPA (`>= 3` visitas) sem acesso ao CEAF.
  - Reduções realistas de `5% a 10%` na entrada incidente projetam economia líquida de **R$ 26,73M a R$ 53,47M** apenas nesta coorte bienal, financiando a expansão da navegação ambulatorial e assistência farmacêutica.
  - **Alocação por Gasto Proporcional (e não Volume Bruto):** Políticas públicas devem mirar UFs com alto gasto médio por paciente e baixa cobertura preventiva de CEAF (ex.: `SC`, `PE` e `RN` frente a `SP` e `CE`), onde a dependência hospitalar SIH eleva custos e mortalidade (`Spearman rho = -0,3938`, `p = 0,0421`; efeitos fixos 27 UFs `OR = 0,5546`).

---

## Slide 9: Tópico 6 da Entrega A - Próximos Passos e Fechamento

**Próximos Passos Científicos e de Implementação no SUS:**
1. **Integração Governamental Segura (Ministério da Saúde / DATASUS):** Pareamento em ambiente protegido com o **SIM** (eliminando censura extra-hospitalar) e **SISAB / e-SUS APS + Farmácia Popular** (capturando estatinas básicas, anti-hipertensivos e controle metabólico longitudinal).
2. **Avaliação da Onda 2024 a 2026 de Dapagliflozina:** Mensurar efetividade e impacto orçamentário após a rápida expansão de `33.148` (`2022-2023`) para `118.495` pacientes (`2024-2025`), incluindo insuficiência cardíaca sem diabetes.
3. **Validação Prospectiva em Rede Regional:** Calibrar o escore de risco incidente (`AUC = 0,7059`) com variáveis clínicas de prontuário eletrônico (fração de ejeção ventricular, troponina e taxa de filtração glomerular) e piloto de busca ativa pós-UPA em Secretarias Estaduais/Municipais de Saúde.

**Mensagem Final (Time 03 Coração Gaudério):**  
*No SUS, quem consome quase 60% do gasto cardiovascular futuro ainda não está na lista de alto custo de hoje: prevenção ambulatorial e acesso ao CEAF salvam vidas e equilibram o orçamento.*
