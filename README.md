**English** | [Português (BR)](README.pt-BR.md) | [Español](README.es.md)

# Study-a-thon 2026 (Team 03 Coração Gaudério)

**The Blind Spot in the SUS Cardiac Budget: Are We Tracking the Right Patients?**

Official repository containing the source code, statistical and econometric analyses, high-resolution scientific figures, A0 poster, full scientific manuscript, and interactive dashboard developed by **Team 03 Coração Gaudério** for the 1st edition of **Study-a-thon 2026**.

**Live interactive dashboard (Portuguese by default, with in-app English and Spanish language switcher):** https://studyathon-2026-coracao-gauderio.streamlit.app/

**Team:**
- Lucas Leonardo Ciaramella Reis (Economist, Data Analytics and Pharmacoeconomics)
- Ulisses Ricalde Dornelles da Silva (Physical Educator and Collective Health)
- Tales Ricalde Dornelles da Silva (Ideation and Product)

---

## 1. Context, Hypotheses, and PECOT Research Question

Under strict fiscal constraints imposed by Brazil's Spending Cap (Constitutional Amendment 95/2016) and the New Fiscal Framework (Complementary Law 200/2023), management of the Unified Health System (SUS) must look beyond static lists of today's highest-spending patients (the current Top 5% snapshot).

We investigated a longitudinal cohort of **460,627 adults** (aged 18 to 100 years) followed between 2022 and 2025 in the **Nexus Cardiometabólico** dataset, covering all 14 ICD-10 cardiovascular and cardiometabolic groups defined by the challenge, with a 2022-2023 baseline window and a 2024-2025 prospective outcome window (excluding 6,348 baseline deaths to prevent immortal time bias and temporal data leakage).

**Hypotheses tested:**
- **H1 (Transience and new entrants):** The ultra-high-cost group (Top 5%) experiences strong regression to the mean across two-year periods, so most future cardiovascular expenditure comes from new incident entrants rather than persistent historical super-utilizers.
- **H2 (Preventive outpatient signal):** Prior access to cardioprotective therapies in the Specialized Component of Pharmaceutical Assistance (CEAF, Brazil's high-cost SUS pharmacy) and outpatient cardiology follow-up are associated with lower risk of critical cost transition and lower in-hospital mortality within homogeneous subgroups of Ischemic Heart Disease (`I20-I25`) and Heart Failure (`I50`).

**PECOT structure:**
- **P (Population):** Adults with cardiovascular and cardiometabolic conditions in the longitudinal Nexus cohort (2022 to 2025, `n = 460,627`).
- **E (Exposure):** Baseline (2022 to 2023) dispensing of cardioprotective medications in CEAF, frequent Emergency Care Unit use (UPA, 3 or more visits), and prior cardiologist consultation.
- **C (Comparison):** Patients without prior CEAF exposure or with different levels of outpatient follow-up, compared within indication and balanced via Overlap Weights (ATO).
- **O (Outcome):** Transition into or persistence in the Top 5% of cardiovascular expenditure (`I00-I99`), total expenditure (SIH and SIA), ICU utilization, and cardiovascular in-hospital death.
- **T (Time):** Baseline window in 2022 to 2023 and prospective outcome window in 2024 to 2025.

---

## 2. Main Findings

- **Expenditure concentration (`I00-I99`, 2024 to 2025):** Strict cardiovascular spending totaled **R$ 921.90 million** (`82.18%` inpatient care in SIH deduplicated by `atendimento_id` and `17.82%` outpatient care in SIA), with `43.72%` zero-cost observations and a median of R$ 22.00. The Top 5% accounted for **64.58%** of total spending.
- **92.83% regression to the mean (H1 confirmed):** Only **7.17%** (`1,652` of `23,032`) of 2022-2023 super-utilizers remained in the Top 5% in 2024-2025. The main fiscal driver was the **21,380 new incident entrants** (`Incidente_Novo_Top5`), who consumed **R$ 550.40 million (`59.70%` of total spending)**, with `79.83%` ICU admission, `9.72%` in-hospital cardiovascular mortality, and only `9.30%` prior CEAF access (versus `18.84%` in the stable group).
- **Risk stratification:** Logistic regression with out-of-sample validation (`70/30`, `n = 437,595`) achieved `AUC-ROC = 0.7059` and a Brier Score of `0.0453`, with a protective signal for baseline CEAF access (`OR = 0.5144`, `-2.46` percentage points).
- **Two-Part Econometrics and Pharmacoeconomics (H2):** The two-part model validated by the Modified Park Test (`lambda = 1.8449`, Gamma family with Log link) and Pregibon Link Test (`p = 2.09e-8`) showed that prior cardiologist consultation is associated with a `21.9%` reduction in conditional positive expenditure (`exp(beta) = 0.7813`). With Overlap Weights (`max SMD = 0.0000`), in `I20-I25` (`n = 93,580`) Clopidogrel was associated with `OR = 0.2259` for Top 5% entry, `OR = 0.3985` for CV death, and `-R$ 1,974.16` in total expenditure; in `I50` (`n = 53,416`), Sacubitril/Valsartan was associated with `OR = 0.7968` for Top 5%, `OR = 0.8256` for CV death, and a `26.1%` reduction in gross hospital spending (SIH).
- **SUS budget impact:** Reductions of `5%`, `10%`, and `20%` in incident Top 5% entry project biennial net savings of **R$ 26.73 million**, **R$ 53.47 million**, and **R$ 106.93 million** (`R$ 25,008.09` saved per avoided incident case). In `I20-I25`, the financial break-even point for active outreach among recurrent UPA users without CEAF reaches **R$ 54.03/patient/month** over 12 months.
- **State-level proportionality and robustness:** São Paulo leads gross expenditure (`R$ 310.14 million`, `40.21%` of the cohort) yet ranks 19th in mean spending per patient (`R$ 1,674.54`), supported by the highest baseline CEAF coverage (`29.61%`), whereas states with higher proportional expenditure show low preventive coverage and high hospital dependence (`SC`: `R$ 3,183.01/patient`, `5.66%` CEAF vs. `CE`: `R$ 1,078.03/patient`, `25.44%` CEAF in samples of ~14.5k patients). Higher CEAF coverage correlated with lower CV mortality across the 27 states (`Spearman rho = -0.3938`, `p = 0.0421`), and individual CEAF protection remained consistent after adjusting for fixed effects across all 27 Brazilian states (`OR = 0.5546`, `p < 0.0001`).

---

## 3. Deliverables and Repository Structure

```text
studyathon_2026/
├── README.md                                        # Project overview (English, GitHub default)
├── README.pt-BR.md                                  # Project overview (Brazilian Portuguese)
├── README.es.md                                     # Project overview (Spanish)
├── requirements.txt
├── .gitignore
├── dados/
│   └── deploy/                                      # Anonymous aggregated cubes (< 2 MB) and dashboard metadata
│       ├── cubo_superutilizadores.parquet
│       ├── curva_anual_persistencia.parquet
│       ├── dicionario_variaveis.json
│       ├── pareto_distribuicao.parquet
│       ├── quantis_superutilizadores.parquet
│       └── resultados_estatisticos.json
├── docs/
│   ├── entrega_a_evidencia_picot.pdf                # Deliverable A: Full scientific manuscript (PDF)
│   └── entrega_a_evidencia_picot.md                 # Scientific manuscript Markdown source
├── reports/
│   ├── figures/                                     # High-resolution scientific figures (300 DPI)
│   │   ├── fig1_pareto_transicao.png
│   │   ├── fig2_forest_plot_preditores.png
│   │   ├── fig3_farmacoeconomia_subgrupos.png
│   │   └── fig4_impacto_orcamentario_sus.png
│   ├── poster/
│   │   ├── gerar_poster.py                          # Portrait A0 poster generator script
│   │   ├── poster_studyathon_2026_time03.pdf        # Deliverable A: Official scientific poster (PDF)
│   │   └── poster_studyathon_2026_time03.png        # High-resolution poster image
│   └── slides/
│       └── apresentacao_studyathon_2026.md          # Final presentation deck script
└── src/
    ├── ingestion/                                   # Longitudinal cohort engineering and bias prevention
    │   ├── auditoria_base.py
    │   └── processar_coorte.py
    ├── analytics/                                   # Statistical modeling, econometrics, BIA, and PDF export
    │   ├── analise_picot.py
    │   ├── exportar_entrega_a_pdf.py
    │   ├── resultados_estatisticos.json
    │   └── sensibilidade_uf_proporcionalidade.py
    └── dashboard/                                   # Deliverable B: Interactive Streamlit + DuckDB + Plotly app
        ├── app.py
        ├── gerar_cubo.py
        ├── i18n.py
        └── queries.py
```

---

## 4. How to Run the Dashboard Locally (Deliverable B)

The interactive dashboard launches in Portuguese by default (with an in-app sidebar switcher for English and Spanish) and reads exclusively from the anonymous aggregated cubes in `dados/deploy/` via DuckDB, responding to filters in under 1 second without requiring the original raw files.

1. Create and activate a Python virtual environment (`3.11+` recommended):
   ```bash
   python -m venv .venv
   ```
   On Windows (PowerShell):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   On Linux/macOS:
   ```bash
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the Streamlit server:
   ```bash
   streamlit run src/dashboard/app.py
   ```
4. Open `http://localhost:8501` in your browser.

---

## 5. Data Governance, Privacy, and Mandatory Citation

- **Privacy and non-redistribution of microdata:** No individual-level microdata or raw/intermediate Nexus files (`dados/raw/` and `dados/processed/`) are tracked in this repository, in compliance with Brazil's General Data Protection Law (LGPD) and the challenge rules. Only source code, aggregated statistical outputs, figures, and official deliverables are included.
- **Mandatory citation for the Nexus Cardiometabólico dataset:**
  Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391.
