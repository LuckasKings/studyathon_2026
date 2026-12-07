"""Internacionalizacao trilingue (pt, en, es) do Dashboard Study-a-thon 2026."""

from __future__ import annotations

from typing import Any

IDIOMA_PADRAO = "pt"
IDIOMAS: dict[str, str] = {
    "pt": "Português",
    "en": "English",
    "es": "Español",
}


def normalizar_idioma(idioma: str | None) -> str:
    """Garante codigo de idioma valido com fallback para portugues."""
    if isinstance(idioma, str) and idioma in IDIOMAS:
        return idioma
    return IDIOMA_PADRAO


PAGINAS_DASHBOARD_I18N: dict[str, tuple[dict[str, str], ...]] = {
    "pt": (
        {
            "chave": "visao_geral",
            "rotulo": "1. Visão Geral",
            "titulo": "Visão Geral: Pergunta, Achados e Síntese",
            "descricao": "Responde às três perguntas centrais e resume os indicadores principais.",
        },
        {
            "chave": "trajetorias",
            "rotulo": "2. Trajetórias",
            "titulo": "Trajetória dos Pacientes (2022-2025)",
            "descricao": "Compara estabilidade, saída do Top 5%, novos entrantes e evolução anual.",
        },
        {
            "chave": "geografia",
            "rotulo": "3. Análise por UF",
            "titulo": "Análise Geográfica e Proporcionalidade por UF",
            "descricao": "Contrasta gasto bruto vs. gasto médio por paciente e cobertura de CEAF nos 27 estados.",
        },
        {
            "chave": "simulador",
            "rotulo": "4. Simulador SUS",
            "titulo": "Simulador Interativo de Impacto Orçamentário",
            "descricao": "Permite testar públicos-alvo, redução de casos, custo mensal e ponto de equilíbrio.",
        },
        {
            "chave": "evidencias",
            "rotulo": "5. Evidências",
            "titulo": "Evidências Estatísticas e Comparação com a Literatura",
            "descricao": "Resultados ajustados na coorte completa, benchmarks internacionais e detalhamento técnico.",
        },
        {
            "chave": "metodologia",
            "rotulo": "6. Metodologia",
            "titulo": "Metodologia Nexus, Downloads em PDF, Limitações e Glossário",
            "descricao": "Disponibiliza o Artigo e Pôster em PDF para download e detalha a pergunta PECOT, metodologia Nexus, limitações e glossário.",
        },
    ),
    "en": (
        {
            "chave": "visao_geral",
            "rotulo": "1. Overview",
            "titulo": "Overview: Question, Findings, and Synthesis",
            "descricao": "Answers the three core questions and summarizes the main indicators.",
        },
        {
            "chave": "trajetorias",
            "rotulo": "2. Trajectories",
            "titulo": "Patient Trajectories (2022-2025)",
            "descricao": "Compares stability, exit from the Top 5%, new entrants, and annual trends.",
        },
        {
            "chave": "geografia",
            "rotulo": "3. State Analysis",
            "titulo": "Geographic Analysis and State Proportionality",
            "descricao": "Contrasts gross spending vs. mean spending per patient and CEAF coverage across 27 states.",
        },
        {
            "chave": "simulador",
            "rotulo": "4. SUS Simulator",
            "titulo": "Interactive Budget Impact Simulator",
            "descricao": "Tests target groups, case reductions, monthly cost, and break-even thresholds.",
        },
        {
            "chave": "evidencias",
            "rotulo": "5. Evidence",
            "titulo": "Statistical Evidence and Literature Comparison",
            "descricao": "Adjusted full-cohort results, international benchmarks, and technical tables.",
        },
        {
            "chave": "metodologia",
            "rotulo": "6. Methodology",
            "titulo": "Nexus Methodology, PDF Downloads, Limitations, and Glossary",
            "descricao": "Provides the full Paper and Poster PDFs for download and details the PECOT question, Nexus benefits, limitations, and glossary.",
        },
    ),
    "es": (
        {
            "chave": "visao_geral",
            "rotulo": "1. Visión General",
            "titulo": "Visión General: Pregunta, Hallazgos y Síntesis",
            "descricao": "Responde a las tres preguntas centrales y resume los indicadores principales.",
        },
        {
            "chave": "trajetorias",
            "rotulo": "2. Trayectorias",
            "titulo": "Trayectoria de los Pacientes (2022-2025)",
            "descricao": "Compara estabilidad, salida del Top 5%, nuevos ingresantes y evolución anual.",
        },
        {
            "chave": "geografia",
            "rotulo": "3. Análisis por UF",
            "titulo": "Análisis Geográfico y Proporcionalidad por Estado (UF)",
            "descricao": "Contrasta el gasto bruto vs. gasto medio por paciente y cobertura CEAF en los 27 estados.",
        },
        {
            "chave": "simulador",
            "rotulo": "4. Simulador SUS",
            "titulo": "Simulador Interactivo de Impacto Presupuestario",
            "descricao": "Permite probar grupos objetivo, reducción de casos, costo mensual y punto de equilibrio.",
        },
        {
            "chave": "evidencias",
            "rotulo": "5. Evidencias",
            "titulo": "Evidencias Estadísticas y Comparación con la Literatura",
            "descricao": "Resultados ajustados en la cohorte completa, referentes internacionales y detalle técnico.",
        },
        {
            "chave": "metodologia",
            "rotulo": "6. Metodología",
            "titulo": "Metodología Nexus, Descargas en PDF, Limitaciones y Glosario",
            "descricao": "Ofrece el Artículo y Póster en PDF para descarga y detalla la pregunta PECOT, metodología Nexus, limitaciones y glosario.",
        },
    ),
}

RECORTES_CLINICOS_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "Geral_CV": "Geral Cardiovascular (I00-I99)",
        "Isquemica_I20_I25": "Doença Isquêmica (I20-I25)",
        "Coracao_IC_I30_I52": "Outras Doenças do Coração e IC (I30-I52 / I50)",
    },
    "en": {
        "Geral_CV": "All Cardiovascular (I00-I99)",
        "Isquemica_I20_I25": "Ischemic Heart Disease (I20-I25)",
        "Coracao_IC_I30_I52": "Other Heart Diseases and HF (I30-I52 / I50)",
    },
    "es": {
        "Geral_CV": "Cardiovascular General (I00-I99)",
        "Isquemica_I20_I25": "Enfermedad Isquémica (I20-I25)",
        "Coracao_IC_I30_I52": "Otras Enfermedades del Corazón e IC (I30-I52 / I50)",
    },
}

NOMES_CURTOS_TRAJ_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "Persistente_Top5": "Persistente Top 5%",
        "Incidente_Novo_Top5": "Incidente (Novo Top 5%)",
        "Transitorio_Saiu": "Transitório (Saiu)",
        "Estavel_Baixo_Custo": "Estável (Baixo Custo)",
    },
    "en": {
        "Persistente_Top5": "Persistent Top 5%",
        "Incidente_Novo_Top5": "Incident (New Top 5%)",
        "Transitorio_Saiu": "Transient (Exited)",
        "Estavel_Baixo_Custo": "Stable (Low Cost)",
    },
    "es": {
        "Persistente_Top5": "Persistente Top 5%",
        "Incidente_Novo_Top5": "Incidente (Nuevo Top 5%)",
        "Transitorio_Saiu": "Transitorio (Salió)",
        "Estavel_Baixo_Custo": "Estable (Bajo Costo)",
    },
}

ROTULOS_TABELA_TRAJ_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "Persistente_Top5": "Persistente (Top 5% nos dois biênios)",
        "Incidente_Novo_Top5": "Incidente (Novo Top 5% em 2024-2025)",
        "Transitorio_Saiu": "Transitório (Saiu do Top 5%)",
        "Estavel_Baixo_Custo": "Estável (Baixo custo nos dois biênios)",
    },
    "en": {
        "Persistente_Top5": "Persistent (Top 5% in both two-year windows)",
        "Incidente_Novo_Top5": "Incident (New Top 5% in 2024-2025)",
        "Transitorio_Saiu": "Transient (Exited the Top 5%)",
        "Estavel_Baixo_Custo": "Stable (Low cost in both two-year windows)",
    },
    "es": {
        "Persistente_Top5": "Persistente (Top 5% en ambos bienios)",
        "Incidente_Novo_Top5": "Incidente (Nuevo Top 5% en 2024-2025)",
        "Transitorio_Saiu": "Transitorio (Salió del Top 5%)",
        "Estavel_Baixo_Custo": "Estable (Bajo costo en ambos bienios)",
    },
}

ROTULOS_RACA_COR_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "BRANCA": "Branca",
        "PARDA": "Parda",
        "PRETA": "Preta",
        "AMARELA": "Amarela",
        "INDIGENA": "Indígena",
        "NAO_DECLARADA": "Não Declarada",
    },
    "en": {
        "BRANCA": "White",
        "PARDA": "Brown (Parda)",
        "PRETA": "Black",
        "AMARELA": "Asian",
        "INDIGENA": "Indigenous",
        "NAO_DECLARADA": "Not Declared",
    },
    "es": {
        "BRANCA": "Blanca",
        "PARDA": "Parda",
        "PRETA": "Negra",
        "AMARELA": "Amarilla",
        "INDIGENA": "Indígena",
        "NAO_DECLARADA": "No Declarada",
    },
}

ROTULOS_SEXO_I18N: dict[str, dict[str, str]] = {
    "pt": {"FEMININO": "Feminino", "MASCULINO": "Masculino"},
    "en": {"FEMININO": "Female", "MASCULINO": "Male"},
    "es": {"FEMININO": "Femenino", "MASCULINO": "Masculino"},
}

ROTULOS_REGIAO_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "Brasil": "Brasil",
        "Sudeste": "Sudeste",
        "Sul": "Sul",
        "Nordeste": "Nordeste",
        "Centro-Oeste": "Centro-Oeste",
        "Norte": "Norte",
    },
    "en": {
        "Brasil": "Brazil",
        "Sudeste": "Southeast",
        "Sul": "South",
        "Nordeste": "Northeast",
        "Centro-Oeste": "Center-West",
        "Norte": "North",
    },
    "es": {
        "Brasil": "Brasil",
        "Sudeste": "Sudeste",
        "Sul": "Sur",
        "Nordeste": "Nordeste",
        "Centro-Oeste": "Centro-Oeste",
        "Norte": "Norte",
    },
}

ROTULOS_PERIODO_PARETO_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "2022-2023 (Linha de Base)": "2022-2023 (Linha de Base)",
        "2024-2025 (Seguimento)": "2024-2025 (Seguimento)",
    },
    "en": {
        "2022-2023 (Linha de Base)": "2022-2023 (Baseline)",
        "2024-2025 (Seguimento)": "2024-2025 (Follow-up)",
    },
    "es": {
        "2022-2023 (Linha de Base)": "2022-2023 (Línea de Base)",
        "2024-2025 (Seguimento)": "2024-2025 (Seguimiento)",
    },
}

ESTRATEGIAS_SIMULADOR_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "upa_sem_ceaf": "Alto risco: UPA frequente (>= 3) sem CEAF (não-Top5 basal)",
        "sem_ceaf": "Lacuna farmacológica: Todos sem CEAF cardioprotetor (não-Top5 basal)",
        "todos_nao_top5": "Cobertura ampla: Todos os pacientes não-Top5 na linha de base",
    },
    "en": {
        "upa_sem_ceaf": "High risk: Frequent UPA visits (>= 3) without CEAF (baseline non-Top 5%)",
        "sem_ceaf": "Pharmacological gap: All without cardioprotective CEAF (baseline non-Top 5%)",
        "todos_nao_top5": "Broad coverage: All baseline non-Top 5% patients",
    },
    "es": {
        "upa_sem_ceaf": "Alto riesgo: UPA frecuente (>= 3) sin CEAF (no-Top 5% basal)",
        "sem_ceaf": "Brecha farmacológica: Todos sin CEAF cardioprotector (no-Top 5% basal)",
        "todos_nao_top5": "Cobertura amplia: Todos los pacientes no-Top 5% en línea de base",
    },
}

EIXOS_EQUIDADE_REGIONAL_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "regiao_res": "Macrorregião de Residência",
        "raca_cor": "Raça/Cor (Equidade)",
        "base_ceaf_qualquer_cv": "Acesso a Terapia Cardioprotetora no CEAF (2022-2023)",
        "base_upa_frequente_3p": "Uso Reativo de UPA >= 3 atendimentos (2022-2023)",
        "faixa_etaria": "Faixa Etária",
    },
    "en": {
        "regiao_res": "Macroregion of Residence",
        "raca_cor": "Race/Skin Color (Equity)",
        "base_ceaf_qualquer_cv": "Cardioprotective CEAF Access (2022-2023)",
        "base_upa_frequente_3p": "Reactive Emergency Care Use >= 3 visits (2022-2023)",
        "faixa_etaria": "Age Group",
    },
    "es": {
        "regiao_res": "Macrorregión de Residencia",
        "raca_cor": "Raza/Color (Equidad)",
        "base_ceaf_qualquer_cv": "Acceso a Terapia Cardioprotectora en CEAF (2022-2023)",
        "base_upa_frequente_3p": "Uso Reactivo de UPA >= 3 visitas (2022-2023)",
        "faixa_etaria": "Grupo Etario",
    },
}

LEGENDA_PECOT_I18N: dict[str, list[tuple[str, str]]] = {
    "pt": [
        ("P", "População"),
        ("E", "Exposição"),
        ("C", "Comparação"),
        ("O", "Desfecho"),
        ("T", "Tempo"),
    ],
    "en": [
        ("P", "Population"),
        ("E", "Exposure"),
        ("C", "Comparison"),
        ("O", "Outcome"),
        ("T", "Time"),
    ],
    "es": [
        ("P", "Población"),
        ("E", "Exposición"),
        ("C", "Comparación"),
        ("O", "Desenlace"),
        ("T", "Tiempo"),
    ],
}

BULLETS_PECOT_I18N: dict[str, list[tuple[str, str, str]]] = {
    "pt": [
        (
            "P",
            "P (População)",
            "460.627 adultos (18 anos ou mais) acompanhados no SUS por condições cardiometabólicas "
            "entre 2022 e 2023 e vivos ao final de 2023.",
        ),
        (
            "E",
            "E (Exposição)",
            "Acesso prévio (2022-2023) a medicamentos cardioprotetores na farmácia de alto custo do SUS "
            "(CEAF: Dapagliflozina, Sacubitril/Valsartana, Atorvastatina e Clopidogrel), consulta com "
            "cardiologista, ecocardiograma, uso frequente de pronto atendimento (UPA) e perfil clínico e regional.",
        ),
        (
            "C",
            "C (Comparação)",
            "Quatro perfis de evolução de gasto (quem permanece nos 5% maiores gastos, quem entra como "
            "caso novo, quem sai do topo após evento agudo e quem segue em baixo custo), além da "
            "comparação entre usuários e não usuários do CEAF na Doença Isquêmica (I20-I25) e na "
            "Insuficiência Cardíaca (I50).",
        ),
        (
            "O",
            "O (Desfecho)",
            "(1) Risco de permanecer ou entrar nos 5% maiores gastos cardiovasculares; (2) gasto total "
            "do SUS com internações hospitalares e atendimentos ambulatoriais; e (3) óbitos ocorridos "
            "durante internações cardiovasculares em 2024-2025.",
        ),
        (
            "T",
            "T (Tempo)",
            "Acompanhamento em dois períodos consecutivos e separados (2022-2023 como ponto de partida "
            "e 2024-2025 para avaliação dos desfechos), complementado pela série anual de 2022 a 2025.",
        ),
    ],
    "en": [
        (
            "P",
            "P (Population)",
            "460,627 adults (aged 18 or older) tracked in SUS for cardiometabolic conditions "
            "between 2022 and 2023 and alive at the end of 2023.",
        ),
        (
            "E",
            "E (Exposure)",
            "Prior access (2022-2023) to cardioprotective medications in Brazil's high-cost SUS pharmacy "
            "(CEAF: Dapagliflozin, Sacubitril/Valsartan, Atorvastatin, and Clopidogrel), cardiologist "
            "consultation, echocardiogram, frequent Emergency Care Unit use (UPA), and clinical/regional profile.",
        ),
        (
            "C",
            "C (Comparison)",
            "Four cost evolution trajectories (staying in the Top 5%, entering as a new incident case, "
            "exiting the top after an acute event, and remaining low cost), plus CEAF users vs. non-users "
            "within Ischemic Heart Disease (I20-I25) and Heart Failure (I50).",
        ),
        (
            "O",
            "O (Outcome)",
            "(1) Risk of remaining in or entering the Top 5% of cardiovascular spending; (2) total SUS "
            "spending across inpatient admissions and outpatient care; and (3) in-hospital deaths during "
            "cardiovascular admissions in 2024-2025.",
        ),
        (
            "T",
            "T (Time)",
            "Follow-up across two consecutive and strictly separated periods (2022-2023 baseline "
            "and 2024-2025 outcome evaluation), complemented by the 2022-2025 annual series.",
        ),
    ],
    "es": [
        (
            "P",
            "P (Población)",
            "460.627 adultos (18 años o más) atendidos en el SUS por condiciones cardiometabólicas "
            "entre 2022 y 2023 y vivos al cierre de 2023.",
        ),
        (
            "E",
            "E (Exposición)",
            "Acceso previo (2022-2023) a medicamentos cardioprotectores en la farmacia de alto costo del SUS "
            "(CEAF: Dapagliflozina, Sacubitril/Valsartán, Atorvastatina y Clopidogrel), consulta con "
            "cardiólogo, ecocardiograma, uso frecuente de urgencias (UPA) y perfil clínico y regional.",
        ),
        (
            "C",
            "C (Comparación)",
            "Cuatro trayectorias de evolución del gasto (quien permanece en el 5% de mayor gasto, quien "
            "ingresa como caso nuevo, quien sale tras un evento agudo y quien sigue en bajo costo), además "
            "de usuarios vs. no usuarios de CEAF en Enfermedad Isquémica (I20-I25) e Insuficiencia Cardíaca (I50).",
        ),
        (
            "O",
            "O (Desenlace)",
            "(1) Riesgo de permanecer o ingresar al 5% de mayor gasto cardiovascular; (2) gasto total del "
            "SUS en hospitalizaciones y atención ambulatoria; y (3) fallecimientos ocurridos durante "
            "hospitalizaciones cardiovasculares en 2024-2025.",
        ),
        (
            "T",
            "T (Tiempo)",
            "Seguimiento en dos períodos consecutivos y separados (2022-2023 como línea de base y "
            "2024-2025 para evaluación de desenlaces), complementado por la serie anual 2022-2025.",
        ),
    ],
}

ROTULOS_TERMOS_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "idade_10": "Idade (+10 anos)",
        "teve_hist_cm_antes_2022": "Histórico cardiometabólico antes de 2022",
        "base_dm": "Diabetes Mellitus (E10-E14)",
        "base_obesidade": "Obesidade registrada (E65-E68)",
        "base_hipertensao": "Hipertensão (I10-I15)",
        "base_isquemica": "Doença Isquêmica (I20-I25)",
        "base_ic": "Insuficiência Cardíaca (I50)",
        "base_cerebrovasc": "Doença Cerebrovascular (I60-I69)",
        "base_arterias": "Doenças Arteriais (I70-I79)",
        "base_drc_ou_dialise": "DRC ou Diálise (N18 / sia_at)",
        "base_oncologia": "Comorbidade Oncológica",
        "base_n_grupos_cm": "Número de grupos cardiometabólicos (multimorbidade)",
        "base_n_int_cv": "Internações CV prévias (por AIH)",
        "base_teve_uti_cv": "UTI Cardiovascular Prévia",
        "base_upa_frequente_3p": "Uso Frequente de UPA (>=3x)",
        "base_teve_cardiologista": "Consulta com Cardiologista",
        "base_teve_ecocardiograma": "Ecocardiograma prévio",
        "base_desloc_intermun_cv": "Deslocamento Intermunicipal CV",
        "base_ceaf_qualquer_cv": "Terapia Cardioprotetora CEAF (Base)",
        "base_ceaf_atorva": "Atorvastatina (CEAF)",
        "base_ceaf_clopid": "Clopidogrel (CEAF)",
        "base_ceaf_sacub": "Sacubitril/Valsartana (CEAF)",
        "base_ceaf_dapa": "Dapagliflozina (CEAF)",
        "log_base_gasto_cv": "Log do Gasto CV Basal (2022-2023)",
        "C(sexo, Treatment('FEMININO'))[T.MASCULINO]": "Sexo Masculino (vs. Feminino)",
        "C(regiao_res, Treatment('Sudeste'))[T.Sul]": "Região Sul (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Nordeste]": "Região Nordeste (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Centro-Oeste]": "Região Centro-Oeste (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Norte]": "Região Norte (vs. Sudeste)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PARDA]": "Raça/Cor Parda (vs. Branca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PRETA]": "Raça/Cor Preta (vs. Branca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.AMARELA]": "Raça/Cor Amarela (vs. Branca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.OUTRAS_NAO_DECL]": "Raça/Cor Outras / Não Declarada (vs. Branca)",
    },
    "en": {
        "idade_10": "Age (+10 years)",
        "teve_hist_cm_antes_2022": "Cardiometabolic history before 2022",
        "base_dm": "Diabetes Mellitus (E10-E14)",
        "base_obesidade": "Recorded Obesity (E65-E68)",
        "base_hipertensao": "Hypertension (I10-I15)",
        "base_isquemica": "Ischemic Heart Disease (I20-I25)",
        "base_ic": "Heart Failure (I50)",
        "base_cerebrovasc": "Cerebrovascular Disease (I60-I69)",
        "base_arterias": "Arterial Diseases (I70-I79)",
        "base_drc_ou_dialise": "CKD or Dialysis (N18 / sia_at)",
        "base_oncologia": "Oncological Comorbidity",
        "base_n_grupos_cm": "Number of cardiometabolic groups (multimorbidity)",
        "base_n_int_cv": "Prior CV hospitalizations (AIH)",
        "base_teve_uti_cv": "Prior Cardiovascular ICU",
        "base_upa_frequente_3p": "Frequent Emergency Care Use (UPA >=3x)",
        "base_teve_cardiologista": "Cardiologist Consultation",
        "base_teve_ecocardiograma": "Prior Echocardiogram",
        "base_desloc_intermun_cv": "Intermunicipal CV Travel",
        "base_ceaf_qualquer_cv": "Cardioprotective CEAF Therapy (Baseline)",
        "base_ceaf_atorva": "Atorvastatin (CEAF)",
        "base_ceaf_clopid": "Clopidogrel (CEAF)",
        "base_ceaf_sacub": "Sacubitril/Valsartan (CEAF)",
        "base_ceaf_dapa": "Dapagliflozin (CEAF)",
        "log_base_gasto_cv": "Log Baseline CV Spending (2022-2023)",
        "C(sexo, Treatment('FEMININO'))[T.MASCULINO]": "Male Sex (vs. Female)",
        "C(regiao_res, Treatment('Sudeste'))[T.Sul]": "South Region (vs. Southeast)",
        "C(regiao_res, Treatment('Sudeste'))[T.Nordeste]": "Northeast Region (vs. Southeast)",
        "C(regiao_res, Treatment('Sudeste'))[T.Centro-Oeste]": "Center-West Region (vs. Southeast)",
        "C(regiao_res, Treatment('Sudeste'))[T.Norte]": "North Region (vs. Southeast)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PARDA]": "Brown / Parda Race (vs. White)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PRETA]": "Black Race (vs. White)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.AMARELA]": "Asian Race (vs. White)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.OUTRAS_NAO_DECL]": "Other / Not Declared Race (vs. White)",
    },
    "es": {
        "idade_10": "Edad (+10 años)",
        "teve_hist_cm_antes_2022": "Antecedente cardiometabólico antes de 2022",
        "base_dm": "Diabetes Mellitus (E10-E14)",
        "base_obesidade": "Obesidad registrada (E65-E68)",
        "base_hipertensao": "Hipertensión (I10-I15)",
        "base_isquemica": "Enfermedad Isquémica (I20-I25)",
        "base_ic": "Insuficiencia Cardíaca (I50)",
        "base_cerebrovasc": "Enfermedad Cerebrovascular (I60-I69)",
        "base_arterias": "Enfermedades Arteriales (I70-I79)",
        "base_drc_ou_dialise": "ERC o Diálisis (N18 / sia_at)",
        "base_oncologia": "Comorbilidad Oncológica",
        "base_n_grupos_cm": "Número de grupos cardiometabólicos (multimorbilidad)",
        "base_n_int_cv": "Hospitalizaciones CV previas (por AIH)",
        "base_teve_uti_cv": "UCI Cardiovascular Previa",
        "base_upa_frequente_3p": "Uso Frecuente de UPA (>=3x)",
        "base_teve_cardiologista": "Consulta con Cardiólogo",
        "base_teve_ecocardiograma": "Ecocardiograma previo",
        "base_desloc_intermun_cv": "Desplazamiento Intermunicipal CV",
        "base_ceaf_qualquer_cv": "Terapia Cardioprotectora CEAF (Base)",
        "base_ceaf_atorva": "Atorvastatina (CEAF)",
        "base_ceaf_clopid": "Clopidogrel (CEAF)",
        "base_ceaf_sacub": "Sacubitril/Valsartán (CEAF)",
        "base_ceaf_dapa": "Dapagliflozina (CEAF)",
        "log_base_gasto_cv": "Log del Gasto CV Basal (2022-2023)",
        "C(sexo, Treatment('FEMININO'))[T.MASCULINO]": "Sexo Masculino (vs. Femenino)",
        "C(regiao_res, Treatment('Sudeste'))[T.Sul]": "Región Sur (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Nordeste]": "Región Nordeste (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Centro-Oeste]": "Región Centro-Oeste (vs. Sudeste)",
        "C(regiao_res, Treatment('Sudeste'))[T.Norte]": "Región Norte (vs. Sudeste)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PARDA]": "Raza/Color Parda (vs. Blanca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.PRETA]": "Raza/Color Negra (vs. Blanca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.AMARELA]": "Raza/Color Amarilla (vs. Blanca)",
        "C(raca_cor_mod, Treatment('BRANCA'))[T.OUTRAS_NAO_DECL]": "Raza/Color Otras / No Declarada (vs. Blanca)",
    },
}

ROTULOS_TERMOS_JSON_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "Hipertensao (I10-I15)": "Hipertensão (I10-I15)",
        "Doenca Isquemica (I20-I25)": "Doença Isquêmica (I20-I25)",
        "Insuficiencia Cardiaca (I50)": "Insuficiência Cardíaca (I50)",
        "Doenca Cerebrovascular (I60-I69)": "Doença Cerebrovascular (I60-I69)",
        "Doencas Arteriais (I70-I79)": "Doenças Arteriais (I70-I79)",
        "DRC ou Dialise (N18/sia_at)": "DRC ou Diálise (N18/sia_at)",
        "DRC ou Dialise (Base)": "DRC ou Diálise (Base)",
        "UTI Cardiovascular Previa": "UTI Cardiovascular Prévia",
        "Ecocardiograma previo": "Ecocardiograma prévio",
        "CEAF Cardioprotetor (Base)": "CEAF Cardioprotetor (Base)",
        "Consulta com Cardiologista": "Consulta com Cardiologista",
        "Uso Frequente de UPA (>=3x)": "Uso Frequente de UPA (>=3x)",
    },
    "en": {
        "Hipertensao (I10-I15)": "Hypertension (I10-I15)",
        "Doenca Isquemica (I20-I25)": "Ischemic Heart Disease (I20-I25)",
        "Insuficiencia Cardiaca (I50)": "Heart Failure (I50)",
        "Doenca Cerebrovascular (I60-I69)": "Cerebrovascular Disease (I60-I69)",
        "Doencas Arteriais (I70-I79)": "Arterial Diseases (I70-I79)",
        "DRC ou Dialise (N18/sia_at)": "CKD or Dialysis (N18/sia_at)",
        "DRC ou Dialise (Base)": "CKD or Dialysis (Baseline)",
        "UTI Cardiovascular Previa": "Prior Cardiovascular ICU",
        "Ecocardiograma previo": "Prior Echocardiogram",
        "CEAF Cardioprotetor (Base)": "Cardioprotective CEAF (Baseline)",
        "Consulta com Cardiologista": "Cardiologist Consultation",
        "Uso Frequente de UPA (>=3x)": "Frequent Emergency Care Use (UPA >=3x)",
        "IMC (kg/m2)": "BMI (kg/m2)",
    },
    "es": {
        "Hipertensao (I10-I15)": "Hipertensión (I10-I15)",
        "Doenca Isquemica (I20-I25)": "Enfermedad Isquémica (I20-I25)",
        "Insuficiencia Cardiaca (I50)": "Insuficiencia Cardíaca (I50)",
        "Doenca Cerebrovascular (I60-I69)": "Enfermedad Cerebrovascular (I60-I69)",
        "Doencas Arteriais (I70-I79)": "Enfermedades Arteriales (I70-I79)",
        "DRC ou Dialise (N18/sia_at)": "ERC o Diálisis (N18/sia_at)",
        "DRC ou Dialise (Base)": "ERC o Diálisis (Base)",
        "UTI Cardiovascular Previa": "UCI Cardiovascular Previa",
        "Ecocardiograma previo": "Ecocardiograma previo",
        "CEAF Cardioprotetor (Base)": "CEAF Cardioprotector (Base)",
        "Consulta com Cardiologista": "Consulta con Cardiólogo",
        "Uso Frequente de UPA (>=3x)": "Uso Frecuente de UPA (>=3x)",
        "IMC (kg/m2)": "IMC (kg/m2)",
    },
}

ROTULOS_BPS_CENARIO_I18N: dict[str, dict[str, str]] = {
    "pt": {
        "BPS_Generico_Conservador": "BPS Genérico Conservador",
        "CONITEC_Naves_2024_Ref": "CONITEC Naves 2024 Ref.",
        "Centralizado_Teto_Marca": "Centralizado Teto Marca",
    },
    "en": {
        "BPS_Generico_Conservador": "BPS Conservative Generic",
        "CONITEC_Naves_2024_Ref": "CONITEC Naves 2024 Ref.",
        "Centralizado_Teto_Marca": "Centralized Brand Cap",
    },
    "es": {
        "BPS_Generico_Conservador": "BPS Genérico Conservador",
        "CONITEC_Naves_2024_Ref": "CONITEC Naves 2024 Ref.",
        "Centralizado_Teto_Marca": "Centralizado Techo Marca",
    },
}

TABELA_COMPARACAO_LITERATURA_I18N: dict[str, list[dict[str, str]]] = {
    "pt": [
        {
            "Eixo do Achado": "Concentração no Top 5%",
            "Referência Verificada": "Wammes et al. (BMJ Open, 2018; doi:10.1136/bmjopen-2018-023113)",
            "Benchmark na Literatura": "Top 5% concentra ~55% do gasto total em saúde",
            "Achado na Coorte SUS (Nexus)": "Top 5% concentra 64,58% do gasto CV (82,18% hospitalar no SIH)",
            "Leitura para Políticas Públicas": "Alta complexidade cardiovascular no SUS concentra ainda mais dispêndios no topo.",
        },
        {
            "Eixo do Achado": "Persistência e Regressão à Média",
            "Referência Verificada": "Wammes et al. (2018) e Finkelstein et al. (N Engl J Med, 2020; doi:10.1056/NEJMsa1906848)",
            "Benchmark na Literatura": "Persistência de 24% a 48% com APS; queda de ~38 pp em Camden por regressão à média",
            "Achado na Coorte SUS (Nexus)": "92,83% deixam o Top 5% (gasto médio cai de R$ 19.806 para R$ 949/pac; mediana R$ 10); 59,70% do gasto vem de 21.380 novos entrantes",
            "Leitura para Políticas Públicas": "Sair do Top 5% reflete retorno real ao padrão de baixo custo; listas históricas alcançam < 5% do gasto futuro.",
        },
        {
            "Eixo do Achado": "Predição de Entrada Incidente",
            "Referência Verificada": "Tamang et al. (BMJ Open, 2017; doi:10.1136/bmjopen-2016-011580) e Chechulin et al. (Healthc Policy, 2014)",
            "Benchmark na Literatura": "Predição de picos de gasto com dados administrativos completos e APS (C-statistic ~0,865)",
            "Achado na Coorte SUS (Nexus)": "AUC-ROC = 0,7059 (Brier = 0,0453; risco observado cresce 13x do 1º decil [0,91%] ao 10º [11,91%] vs. 12,05% predito) e 0,7139 com efeitos fixos por UF sem APS",
            "Leitura para Políticas Públicas": "Mesmo sem prontuário ou APS, registros do SIA+SIH já estratificam e calibram risco antes da UTI.",
        },
        {
            "Eixo do Achado": "Sacubitril/Valsartana em IC (I50)",
            "Referência Verificada": "PARADIGM-HF, McMurray et al. (N Engl J Med, 2014; doi:10.1056/NEJMoa1409077)",
            "Benchmark na Literatura": "Hospitalização por IC HR = 0,79 e óbito CV HR = 0,80 vs. enalapril",
            "Achado na Coorte SUS (Nexus)": "ATO em I50: OR = 0,7968 (Top 5%), OR = 0,8256 (óbito CV) e -26,1% no gasto hospitalar SIH bruto",
            "Leitura para Políticas Públicas": "No SUS, associou-se a menor internação e óbito de forma alinhada ao ensaio clínico; gasto total sobe apenas pelo faturamento CEAF.",
        },
        {
            "Eixo do Achado": "Clopidogrel em Doença Isquêmica (I20-I25)",
            "Referência Verificada": "CURE Trial, Yusuf et al. (N Engl J Med, 2001; doi:10.1056/NEJMoa010746)",
            "Benchmark na Literatura": "Risco 20% menor de eventos CV maiores (RR = 0,80)",
            "Achado na Coorte SUS (Nexus)": "ATO em I20-I25: OR = 0,2259 (Top 5%), OR = 0,3985 (óbito CV) e -R$ 1.974,16",
            "Leitura para Políticas Públicas": "Associação mais intensa no mundo real une o efeito do fármaco à vinculação ambulatorial contínua.",
        },
        {
            "Eixo do Achado": "Atorvastatina em Doença Isquêmica (I20-I25)",
            "Referência Verificada": "CTT Collaboration (Lancet, 2010; doi:10.1016/S0140-6736(10)61350-5)",
            "Benchmark na Literatura": "Risco 15% a 22% menor (RR ~0,78 a 0,85) por mmol/L de LDL-C em eventos maiores",
            "Achado na Coorte SUS (Nexus)": "ATO em I20-I25: OR = 0,8792 (Top 5%) e OR = 0,8517 (óbito CV; p = 0,064)",
            "Leitura para Políticas Públicas": "Magnitude associada no SUS converge estreitamente com a meta-análise de 170 mil participantes.",
        },
        {
            "Eixo do Achado": "Dapagliflozina em IC e Custo Grupo 1A",
            "Referência Verificada": "DAPA-HF (NEJM, 2019; doi:10.1056/NEJMoa1911303) e Naves et al. (Lancet Reg Health Am, 2024; doi:10.1016/j.lana.2024.100968)",
            "Benchmark na Literatura": "HR = 0,70 em piora de IC (com e sem DM2); custo SUS ~R$ 125/mês (US$ 299,90/ano)",
            "Achado na Coorte SUS (Nexus)": "0/49.193 sem DM2 em 2022-23 (PCDT); OR = 1,33 n.s. em IC+DM2; R$ 154,08M em S6 BPS",
            "Leitura para Políticas Públicas": "Revela lacuna de implementação do PCDT em 2022-23 e exige valoração externa BPS fora do SIA.",
        },
        {
            "Eixo do Achado": "Seguimento Clínico, UFs e Restrição Fiscal",
            "Referência Verificada": "Hernandez et al. (JAMA, 2010; doi:10.1001/jama.2010.533), Oliveira GMM et al. (Arq Bras Cardiol, 2024) e Castro/Funcia (2019)",
            "Benchmark na Literatura": "Seguimento precoce associa-se a menos reinternações; IC/IAM/AVC pressionam SIH sob EC nº 95 e LC nº 200",
            "Achado na Coorte SUS (Nexus)": "Consulta com cardiologista associou-se a gasto positivo 21,9% menor; SP vs. SC/PE/RN; cenário simulado (-10% entrantes) estima R$ 53,47M",
            "Leitura para Políticas Públicas": "Alocar prevenção pelo gasto proporcional e cobertura CEAF (farmácia de alto custo) potencializa alívio fiscal estimado no SUS.",
        },
    ],
    "en": [
        {
            "Finding Dimension": "Top 5% Concentration",
            "Verified Reference": "Wammes et al. (BMJ Open, 2018; doi:10.1136/bmjopen-2018-023113)",
            "Literature Benchmark": "Top 5% accounts for ~55% of total health spending",
            "SUS Cohort Finding (Nexus)": "Top 5% accounts for 64.58% of CV spending (82.18% inpatient in SIH)",
            "Public Policy Implication": "High-complexity CV care in SUS concentrates spending even more heavily at the top.",
        },
        {
            "Finding Dimension": "Persistence & Regression to the Mean",
            "Verified Reference": "Wammes et al. (2018) and Finkelstein et al. (N Engl J Med, 2020; doi:10.1056/NEJMsa1906848)",
            "Literature Benchmark": "Persistence of 24% to 48% with primary care; ~38 pp drop in Camden due to regression to the mean",
            "SUS Cohort Finding (Nexus)": "92.83% exit Top 5% (mean falls from R$ 19,806 to R$ 949/patient; median R$ 10); 59.70% of spending comes from 21,380 new entrants",
            "Public Policy Implication": "Exiting Top 5% reflects real return to low cost; static historical lists capture < 5% of future spending.",
        },
        {
            "Finding Dimension": "Incident Entry Prediction",
            "Verified Reference": "Tamang et al. (BMJ Open, 2017; doi:10.1136/bmjopen-2016-011580) and Chechulin et al. (Healthc Policy, 2014)",
            "Literature Benchmark": "Cost spike prediction with full claims and primary care (C-statistic ~0.865)",
            "SUS Cohort Finding (Nexus)": "AUC-ROC = 0.7059 (Brier = 0.0453; observed risk grows 13x from 1st decile [0.91%] to 10th [11.91%] vs. 12.05% predicted) and 0.7139 with state fixed effects",
            "Public Policy Implication": "Even without EHR or primary care, SIA+SIH records stratify and calibrate risk before ICU admission.",
        },
        {
            "Finding Dimension": "Sacubitril/Valsartan in HF (I50)",
            "Verified Reference": "PARADIGM-HF, McMurray et al. (N Engl J Med, 2014; doi:10.1056/NEJMoa1409077)",
            "Literature Benchmark": "HF hospitalization HR = 0.79 and CV death HR = 0.80 vs. enalapril",
            "SUS Cohort Finding (Nexus)": "ATO in I50: OR = 0.7968 (Top 5%), OR = 0.8256 (CV death) and -26.1% gross SIH hospital spending",
            "Public Policy Implication": "In SUS, associated with fewer admissions and deaths consistent with the trial; total spending rises only from CEAF drug billing.",
        },
        {
            "Finding Dimension": "Clopidogrel in Ischemic Heart Disease (I20-I25)",
            "Verified Reference": "CURE Trial, Yusuf et al. (N Engl J Med, 2001; doi:10.1056/NEJMoa010746)",
            "Literature Benchmark": "20% lower risk of major CV events (RR = 0.80)",
            "SUS Cohort Finding (Nexus)": "ATO in I20-I25: OR = 0.2259 (Top 5%), OR = 0.3985 (CV death) and -R$ 1,974.16",
            "Public Policy Implication": "Stronger real-world association combines drug efficacy with continuous outpatient linkage.",
        },
        {
            "Finding Dimension": "Atorvastatin in Ischemic Heart Disease (I20-I25)",
            "Verified Reference": "CTT Collaboration (Lancet, 2010; doi:10.1016/S0140-6736(10)61350-5)",
            "Literature Benchmark": "15% to 22% lower risk (RR ~0.78 to 0.85) per mmol/L LDL-C for major events",
            "SUS Cohort Finding (Nexus)": "ATO in I20-I25: OR = 0.8792 (Top 5%) and OR = 0.8517 (CV death; p = 0.064)",
            "Public Policy Implication": "Real-world SUS magnitude closely converges with the 170,000-participant meta-analysis.",
        },
        {
            "Finding Dimension": "Dapagliflozin in HF and Group 1A Cost",
            "Verified Reference": "DAPA-HF (NEJM, 2019; doi:10.1056/NEJMoa1911303) and Naves et al. (Lancet Reg Health Am, 2024; doi:10.1016/j.lana.2024.100968)",
            "Literature Benchmark": "HR = 0.70 for HF worsening (with or without T2DM); SUS cost ~R$ 125/month (US$ 299.90/year)",
            "SUS Cohort Finding (Nexus)": "0/49,193 without T2DM in 2022-23 (PCDT); OR = 1.33 n.s. in HF+T2DM; R$ 154.08M in S6 BPS",
            "Public Policy Implication": "Exposes a 2022-23 clinical guideline rollout gap and requires external BPS pricing outside SIA.",
        },
        {
            "Finding Dimension": "Follow-up, States & Fiscal Constraint",
            "Verified Reference": "Hernandez et al. (JAMA, 2010; doi:10.1001/jama.2010.533), Oliveira GMM et al. (Arq Bras Cardiol, 2024) and Castro/Funcia (2019)",
            "Literature Benchmark": "Early follow-up reduces readmissions; HF/AMI/stroke strain SIH under EC 95 and LC 200",
            "SUS Cohort Finding (Nexus)": "Cardiologist visit associated with 21.9% lower positive cost; SP vs. SC/PE/RN; -10% entrants scenario estimates R$ 53.47M savings",
            "Public Policy Implication": "Targeting prevention by proportional spending and CEAF coverage maximizes potential SUS fiscal relief.",
        },
    ],
    "es": [
        {
            "Eje del Hallazgo": "Concentración en el Top 5%",
            "Referencia Verificada": "Wammes et al. (BMJ Open, 2018; doi:10.1136/bmjopen-2018-023113)",
            "Referente en la Literatura": "El Top 5% concentra ~55% del gasto total en salud",
            "Hallazgo en Cohorte SUS (Nexus)": "El Top 5% concentra 64,58% del gasto CV (82,18% hospitalario en SIH)",
            "Lectura para Políticas Públicas": "La alta complejidad cardiovascular en el SUS concentra aún más el gasto en la cima.",
        },
        {
            "Eje del Hallazgo": "Persistencia y Regresión a la Media",
            "Referencia Verificada": "Wammes et al. (2018) y Finkelstein et al. (N Engl J Med, 2020; doi:10.1056/NEJMsa1906848)",
            "Referente en la Literatura": "Persistencia del 24% al 48% con APS; caída de ~38 pp en Camden por regresión a la media",
            "Hallazgo en Cohorte SUS (Nexus)": "92,83% deja el Top 5% (gasto medio cae de R$ 19.806 a R$ 949/pac; mediana R$ 10); 59,70% del gasto proviene de 21.380 nuevos ingresantes",
            "Lectura para Políticas Públicas": "Salir del Top 5% refleja retorno real al bajo costo; listas históricas captan < 5% del gasto futuro.",
        },
        {
            "Eje del Hallazgo": "Predicción de Ingreso Incidente",
            "Referencia Verificada": "Tamang et al. (BMJ Open, 2017; doi:10.1136/bmjopen-2016-011580) y Chechulin et al. (Healthc Policy, 2014)",
            "Referente en la Literatura": "Predicción de picos de gasto con datos administrativos completos y APS (C-statistic ~0,865)",
            "Hallazgo en Cohorte SUS (Nexus)": "AUC-ROC = 0,7059 (Brier = 0,0453; riesgo observado crece 13x del 1er decil [0,91%] al 10o [11,91%] vs. 12,05% predicho) y 0,7139 con efectos fijos por UF",
            "Lectura para Políticas Públicas": "Incluso sin historia clínica ni APS, los registros SIA+SIH ya estratifican y calibran el riesgo antes de la UCI.",
        },
        {
            "Eje del Hallazgo": "Sacubitril/Valsartán en IC (I50)",
            "Referencia Verificada": "PARADIGM-HF, McMurray et al. (N Engl J Med, 2014; doi:10.1056/NEJMoa1409077)",
            "Referente en la Literatura": "Hospitalización por IC HR = 0,79 y muerte CV HR = 0,80 vs. enalapril",
            "Hallazgo en Cohorte SUS (Nexus)": "ATO en I50: OR = 0,7968 (Top 5%), OR = 0,8256 (muerte CV) y -26,1% en gasto hospitalario SIH bruto",
            "Lectura para Políticas Públicas": "En el SUS, se asoció a menor hospitalización y muerte en línea con el ensayo; el gasto total sube solo por facturación CEAF.",
        },
        {
            "Eje del Hallazgo": "Clopidogrel en Enfermedad Isquémica (I20-I25)",
            "Referencia Verificada": "CURE Trial, Yusuf et al. (N Engl J Med, 2001; doi:10.1056/NEJMoa010746)",
            "Referente en la Literatura": "Riesgo 20% menor de eventos CV mayores (RR = 0,80)",
            "Hallazgo en Cohorte SUS (Nexus)": "ATO en I20-I25: OR = 0,2259 (Top 5%), OR = 0,3985 (muerte CV) y -R$ 1.974,16",
            "Lectura para Políticas Públicas": "La asociación más fuerte en el mundo real une el efecto del fármaco con la vinculación ambulatoria continua.",
        },
        {
            "Eje del Hallazgo": "Atorvastatina en Enfermedad Isquémica (I20-I25)",
            "Referencia Verificada": "CTT Collaboration (Lancet, 2010; doi:10.1016/S0140-6736(10)61350-5)",
            "Referente en la Literatura": "Riesgo 15% a 22% menor (RR ~0,78 a 0,85) por mmol/L de LDL-C en eventos mayores",
            "Hallazgo en Cohorte SUS (Nexus)": "ATO en I20-I25: OR = 0,8792 (Top 5%) y OR = 0,8517 (muerte CV; p = 0,064)",
            "Lectura para Políticas Públicas": "La magnitud observada en el SUS converge estrechamente con el metaanálisis de 170 mil participantes.",
        },
        {
            "Eje del Hallazgo": "Dapagliflozina en IC y Costo Grupo 1A",
            "Referencia Verificada": "DAPA-HF (NEJM, 2019; doi:10.1056/NEJMoa1911303) y Naves et al. (Lancet Reg Health Am, 2024; doi:10.1016/j.lana.2024.100968)",
            "Referente en la Literatura": "HR = 0,70 en empeoramiento de IC (con y sin DM2); costo SUS ~R$ 125/mes (US$ 299,90/año)",
            "Hallazgo en Cohorte SUS (Nexus)": "0/49.193 sin DM2 en 2022-23 (PCDT); OR = 1,33 n.s. en IC+DM2; R$ 154,08M en S6 BPS",
            "Lectura para Políticas Públicas": "Revela una brecha de implementación del protocolo en 2022-23 y exige valoración externa BPS fuera del SIA.",
        },
        {
            "Eje del Hallazgo": "Seguimiento Clínico, Estados y Restricción Fiscal",
            "Referencia Verificada": "Hernandez et al. (JAMA, 2010; doi:10.1001/jama.2010.533), Oliveira GMM et al. (Arq Bras Cardiol, 2024) y Castro/Funcia (2019)",
            "Referente en la Literatura": "El seguimiento temprano reduce reingresos; IC/IAM/ACV presionan el SIH bajo EC 95 y LC 200",
            "Hallazgo en Cohorte SUS (Nexus)": "Consulta con cardiólogo asociada a gasto positivo 21,9% menor; SP vs. SC/PE/RN; escenario (-10% ingresantes) estima R$ 53,47M",
            "Lectura para Políticas Públicas": "Asignar prevención según gasto proporcional y cobertura CEAF maximiza el alivio fiscal estimado en el SUS.",
        },
    ],
}

TERMOS_GLOSSARIO_ESSENCIAIS_I18N: dict[str, list[dict[str, str]]] = {
    "pt": [
        {
            "Categoria": "Sistemas e Saúde Pública",
            "Termo / Sigla": "SUS",
            "Explicação": (
                "Sistema Único de Saúde: sistema nacional público, universal e gratuito do Brasil, "
                "responsável por consultas, exames, medicamentos e internações."
            ),
        },
        {
            "Categoria": "Sistemas e Saúde Pública",
            "Termo / Sigla": "SIH",
            "Explicação": (
                "Sistema de Informações Hospitalares do SUS: registra as internações hospitalares (AIH), "
                "diárias, uso de UTI, valores pagos e óbitos ocorridos dentro do hospital."
            ),
        },
        {
            "Categoria": "Sistemas e Saúde Pública",
            "Termo / Sigla": "SIA",
            "Explicação": (
                "Sistema de Informações Ambulatoriais do SUS: reúne atendimentos ambulatoriais especializados, "
                "exames de alta complexidade, pronto atendimento e dispensação de medicamentos."
            ),
        },
        {
            "Categoria": "Sistemas e Saúde Pública",
            "Termo / Sigla": "CEAF",
            "Explicação": (
                "Componente Especializado da Assistência Farmacêutica (farmácia de alto custo do SUS, "
                "registrado no subsistema SIA-AM): fornece medicamentos cardioprotetores como Dapagliflozina, "
                "Sacubitril/Valsartana, Atorvastatina e Clopidogrel."
            ),
        },
        {
            "Categoria": "Sistemas e Saúde Pública",
            "Termo / Sigla": "UPA",
            "Explicação": (
                "Unidade de Pronto Atendimento: serviço de urgência e emergência intermediário. "
                "Três ou mais passagens em 2022-2023 sinalizam cuidado reativo por descompensação clínica."
            ),
        },
        {
            "Categoria": "Metodologia e Trajetórias",
            "Termo / Sigla": "PECOT",
            "Explicação": (
                "Estrutura científica que organiza a População (P), Exposição (E), Comparação (C), "
                "Desfecho ou Outcome (O) e janela de Tempo (T) analisados no estudo."
            ),
        },
        {
            "Categoria": "Metodologia e Trajetórias",
            "Termo / Sigla": "Top 5% (Super-Utilizadores)",
            "Explicação": (
                "Os 5% de pacientes com maior gasto cardiovascular no SUS em cada biênio "
                "(acima do percentil 95). Concentram mais de 64% do gasto cardiovascular total em 2024-2025."
            ),
        },
        {
            "Categoria": "Metodologia e Trajetórias",
            "Termo / Sigla": "Saída do Top 5% vs. Retorno à Média",
            "Explicação": (
                "Fenômeno observado quando pacientes com gasto muito elevado em um biênio retornam a níveis "
                "menores no período seguinte após um evento agudo, enquanto novos pacientes entram no Top 5%."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "OR (Razão de Chances)",
            "Explicação": (
                "Medida de associação que compara a chance de um evento ocorrer em um grupo frente ao grupo "
                "de referência. Valores acima de 1 indicam maior chance observada; abaixo de 1, menor chance observada."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "IC 95% (Intervalo de Confiança)",
            "Explicação": (
                "Faixa de valores na qual se espera que a estimativa populacional esteja com 95% de confiança. "
                "Quando não cruza 1 (em razões) ou 0 (em diferenças), a associação é estatisticamente significativa."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "AUC-ROC",
            "Explicação": (
                "Métrica de discriminação de modelos preditivos que varia de 0,5 (acaso) a 1,0 (separação perfeita). "
                "Mede a capacidade de distinguir quem entra de quem não entra no Top 5%."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "Calibração por Decis",
            "Explicação": (
                "Avaliação que divide os pacientes em 10 grupos ordenados por risco previsto e compara a taxa "
                "média estimada pelo modelo com a proporção observada nos dados reais."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "Escore de Brier",
            "Explicação": (
                "Erro quadrático médio das probabilidades previstas pelo modelo (de 0 a 1). "
                "Valores menores indicam previsões mais próximas do desfecho observado."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "Modelo em Duas Partes",
            "Explicação": (
                "Estratégia estatística para custos em saúde em dois passos: primeiro estima a chance de haver "
                "algum gasto (Logit) e depois estima o valor em reais entre quem teve gasto positivo (GLM Gamma)."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "Overlap Weights (ATO)",
            "Explicação": (
                "Técnica de ponderação estatística que equilibra características basais entre usuários e não usuários "
                "de medicamentos dentro da mesma doença (I20-I25 ou I50), focando em perfis clínicos sobrepostos."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "Ponto de Equilíbrio",
            "Explicação": (
                "Custo máximo mensal por paciente acompanhado para que a economia potencial estimada com internações "
                "evitadas iguale exatamente o investimento no programa simulado."
            ),
        },
        {
            "Categoria": "Estatística e Economia",
            "Termo / Sigla": "ROI (Retorno sobre Investimento)",
            "Explicação": (
                "Razão entre a economia bruta estimada em atendimentos evitados e o custo total do programa simulado. "
                "Valores acima de 1,0x indicam retorno financeiro potencial positivo no cenário."
            ),
        },
    ],
    "en": [
        {
            "Category": "Health Systems & Public Policy",
            "Term / Acronym": "SUS",
            "Explanation": (
                "Brazil's Unified Health System (Sistema Único de Saúde): national universal, free public "
                "health system providing consultations, diagnostics, medicines, and hospitalizations."
            ),
        },
        {
            "Category": "Health Systems & Public Policy",
            "Term / Acronym": "SIH",
            "Explanation": (
                "SUS Hospital Information System: records inpatient admissions (AIH), length of stay, ICU days, "
                "reimbursed amounts, and in-hospital deaths."
            ),
        },
        {
            "Category": "Health Systems & Public Policy",
            "Term / Acronym": "SIA",
            "Explanation": (
                "SUS Outpatient Information System: captures specialized outpatient care, high-complexity "
                "diagnostics, emergency visits, and high-cost medication dispensing."
            ),
        },
        {
            "Category": "Health Systems & Public Policy",
            "Term / Acronym": "CEAF",
            "Explanation": (
                "Specialized Component of Pharmaceutical Assistance (SUS high-cost pharmacy recorded in SIA-AM): "
                "dispenses cardioprotective drugs such as Dapagliflozin, Sacubitril/Valsartan, Atorvastatin, and Clopidogrel."
            ),
        },
        {
            "Category": "Health Systems & Public Policy",
            "Term / Acronym": "UPA",
            "Explanation": (
                "Emergency Care Unit (Unidade de Pronto Atendimento): intermediate urgent care facility. "
                "Three or more visits in 2022-2023 signal reactive care due to clinical decompensation."
            ),
        },
        {
            "Category": "Methodology & Trajectories",
            "Term / Acronym": "PECOT",
            "Explanation": (
                "Scientific framework organizing Population (P), Exposure (E), Comparison (C), Outcome (O), "
                "and Time window (T) evaluated in the study."
            ),
        },
        {
            "Category": "Methodology & Trajectories",
            "Term / Acronym": "Top 5% (Super-Utilizers)",
            "Explanation": (
                "The 5% of patients with highest cardiovascular spending in SUS in each two-year period "
                "(above the 95th percentile). They concentrate over 64% of total cardiovascular spending in 2024-2025."
            ),
        },
        {
            "Category": "Methodology & Trajectories",
            "Term / Acronym": "Top 5% Exit vs. Regression to the Mean",
            "Explanation": (
                "Phenomenon observed when patients with very high spending in one period return to lower "
                "levels in the following period after an acute event, while new patients enter the Top 5%."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "OR (Odds Ratio)",
            "Explanation": (
                "Association measure comparing the odds of an event in an exposed group versus a reference group. "
                "Values above 1 indicate higher observed odds; below 1, lower observed odds."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "95% CI (Confidence Interval)",
            "Explanation": (
                "Range expected to contain the population parameter with 95% confidence. When it does not "
                "cross 1 (for ratios) or 0 (for differences), the association is statistically significant."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "AUC-ROC",
            "Explanation": (
                "Discrimination metric for predictive models ranging from 0.5 (chance) to 1.0 (perfect separation). "
                "Measures ability to distinguish Top 5% entrants from non-entrants."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "Decile Calibration",
            "Explanation": (
                "Assessment dividing patients into 10 ordered risk deciles and comparing mean predicted "
                "probability against observed incidence in real data."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "Brier Score",
            "Explanation": (
                "Mean squared error of predicted probabilities (from 0 to 1). Lower values indicate closer "
                "agreement between predicted risk and observed outcomes."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "Two-Part Model",
            "Explanation": (
                "Two-stage health cost modeling strategy: first models the probability of positive spending "
                "(Logit) and then models spending magnitude among positive spenders (Gamma GLM)."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "Overlap Weights (ATO)",
            "Explanation": (
                "Propensity weighting technique that balances baseline covariates between treated and untreated "
                "patients within the same condition (I20-I25 or I50), emphasizing clinically overlapping profiles."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "Break-Even Threshold",
            "Explanation": (
                "Maximum monthly navigation cost per enrolled patient for estimated potential savings from "
                "avoided hospitalizations to exactly equal total simulated program expenditure."
            ),
        },
        {
            "Category": "Statistics & Health Economics",
            "Term / Acronym": "ROI (Return on Investment)",
            "Explanation": (
                "Ratio between estimated gross savings from avoided care and total simulated program cost. "
                "Values above 1.0x indicate a positive simulated financial balance."
            ),
        },
    ],
    "es": [
        {
            "Categoría": "Sistemas y Salud Pública",
            "Término / Sigla": "SUS",
            "Explicación": (
                "Sistema Único de Salud de Brasil: sistema nacional público, universal y gratuito, "
                "responsable de consultas, exámenes, medicamentos y hospitalizaciones."
            ),
        },
        {
            "Categoría": "Sistemas y Salud Pública",
            "Término / Sigla": "SIH",
            "Explicación": (
                "Sistema de Información Hospitalaria del SUS: registra hospitalizaciones (AIH), estadías, "
                "uso de UCI, valores reembolsados y defunciones ocurridas dentro del hospital."
            ),
        },
        {
            "Categoría": "Sistemas y Salud Pública",
            "Término / Sigla": "SIA",
            "Explicación": (
                "Sistema de Información Ambulatoria del SUS: reúne atenciones ambulatorias especializadas, "
                "exámenes de alta complejidad, urgencias y dispensación de medicamentos."
            ),
        },
        {
            "Categoría": "Sistemas y Salud Pública",
            "Término / Sigla": "CEAF",
            "Explicación": (
                "Componente Especializado de Asistencia Farmacéutica (farmacia de alto costo del SUS, "
                "registrada en SIA-AM): suministra cardioprotectores como Dapagliflozina, Sacubitril/Valsartán, Atorvastatina y Clopidogrel."
            ),
        },
        {
            "Categoría": "Sistemas y Salud Pública",
            "Término / Sigla": "UPA",
            "Explicación": (
                "Unidad de Pronto Atendimento: servicio intermedio de urgencias y emergencias. "
                "Tres o más visitas en 2022-2023 señalan atención reactiva por descompensación clínica."
            ),
        },
        {
            "Categoría": "Metodología y Trayectorias",
            "Término / Sigla": "PECOT",
            "Explicación": (
                "Estructura científica que organiza Población (P), Exposición (E), Comparación (C), "
                "Desenlace u Outcome (O) y ventana de Tiempo (T) evaluados en el estudio."
            ),
        },
        {
            "Categoría": "Metodología y Trayectorias",
            "Término / Sigla": "Top 5% (Superutilizadores)",
            "Explicación": (
                "El 5% de pacientes con mayor gasto cardiovascular en el SUS en cada bienio "
                "(por encima del percentil 95). Concentran más del 64% del gasto CV total en 2024-2025."
            ),
        },
        {
            "Categoría": "Metodología y Trayectorias",
            "Término / Sigla": "Salida del Top 5% vs. Regresión a la Media",
            "Explicación": (
                "Fenómeno observado cuando pacientes con gasto muy elevado en un bienio retornan a niveles "
                "menores en el período siguiente tras un evento agudo, mientras nuevos pacientes ingresan al Top 5%."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "OR (Razón de Momios / Odds Ratio)",
            "Explicación": (
                "Medida de asociación que compara la probabilidad relativa de un evento frente al grupo de "
                "referencia. Valores mayores a 1 indican mayor chance observada; menores a 1, menor chance observada."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "IC 95% (Intervalo de Confianza)",
            "Explicación": (
                "Rango de valores donde se espera que esté el parámetro poblacional con 95% de confianza. "
                "Cuando no cruza 1 (en razones) o 0 (en diferencias), la asociación es estadísticamente significativa."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "AUC-ROC",
            "Explicación": (
                "Métrica de discriminación predictiva que varía de 0,5 (azar) a 1,0 (separación perfecta). "
                "Mide la capacidad de distinguir quién ingresa de quién no ingresa al Top 5%."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "Calibración por Deciles",
            "Explicación": (
                "Evaluación que divide a los pacientes en 10 grupos ordenados por riesgo predicho y compara la "
                "tasa media estimada por el modelo con la proporción observada en datos reales."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "Puntaje de Brier",
            "Explicación": (
                "Error cuadrático medio de las probabilidades predichas por el modelo (de 0 a 1). "
                "Valores menores indican predicciones más cercanas al desenlace observado."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "Modelo en Dos Partes",
            "Explicación": (
                "Estrategia estadística para costos en salud en dos pasos: primero estima la probabilidad de "
                "tener gasto positivo (Logit) y luego el monto entre quienes tuvieron gasto positivo (GLM Gamma)."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "Overlap Weights (ATO)",
            "Explicación": (
                "Técnica de ponderación por puntaje de propensión que equilibra características basales dentro "
                "de la misma enfermedad (I20-I25 o I50), enfocándose en perfiles clínicos superpuestos."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "Punto de Equilibrio",
            "Explicación": (
                "Costo mensual máximo por paciente seguido para que el ahorro potencial estimado por "
                "hospitalizaciones evitadas iguale exactamente la inversión del programa simulado."
            ),
        },
        {
            "Categoría": "Estadística y Economía",
            "Término / Sigla": "ROI (Retorno sobre la Inversión)",
            "Explicación": (
                "Razón entre el ahorro bruto estimado en atenciones evitadas y el costo total del programa "
                "simulado. Valores sobre 1,0x indican retorno financiero potencial positivo."
            ),
        },
    ],
}

DIMENSOES_GLOSSARIO_I18N: dict[str, dict[str, str]] = {
    "en": {
        "recorte_clinico": "Selected clinical cohort slice: Geral_CV (I00-I99), Isquemica_I20_I25 (I20-I25), or Coracao_IC_I30_I52 (I30-I52 / I50).",
        "tem_ic_i50": "Indicator (0/1) of Heart Failure diagnosis (ICD-10 I50) at baseline or follow-up.",
        "trajetoria_cv": "Two-year Top 5% CV spending trajectory between 2022-2023 and 2024-2025 (Persistente_Top5, Incidente_Novo_Top5, Transitorio_Saiu, Estavel_Baixo_Custo).",
        "regiao_res": "Patient macroregion of residence.",
        "uf_res": "Patient state (UF) of residence.",
        "faixa_etaria": "Age group at the first recorded cardiometabolic event (18-39, 40-59, 60-74, 75+).",
        "sexo": "Recorded sex (FEMININO = Female, MASCULINO = Male).",
        "raca_cor": "Recorded race/skin color with explicit NAO_DECLARADA (Not Declared) category.",
        "base_ceaf_qualquer_cv": "Indicator (0/1) of baseline dispensing of at least one cardioprotective CEAF drug (Dapagliflozin, Sacubitril/Valsartan, Atorvastatin, or Clopidogrel) in 2022-2023.",
        "base_upa_frequente_3p": "Indicator (0/1) of frequent Emergency Care Unit use (UPA >= 3 visits in 2022-2023).",
    },
    "es": {
        "recorte_clinico": "Recorte clínico seleccionado: Geral_CV (I00-I99), Isquemica_I20_I25 (I20-I25) o Coracao_IC_I30_I52 (I30-I52 / I50).",
        "tem_ic_i50": "Indicador (0/1) de registro de Insuficiencia Cardíaca (CIE-10 I50) en línea de base o seguimiento.",
        "trajetoria_cv": "Trayectoria económica Top 5% CV entre 2022-2023 y 2024-2025 (Persistente_Top5, Incidente_Novo_Top5, Transitorio_Saiu, Estavel_Baixo_Custo).",
        "regiao_res": "Macrorregión de residencia del paciente.",
        "uf_res": "Unidad Federativa (estado) de residencia del paciente.",
        "faixa_etaria": "Grupo etario en el primer evento cardiometabólico registrado (18-39, 40-59, 60-74, 75+).",
        "sexo": "Sexo registrado (FEMININO = Femenino, MASCULINO = Masculino).",
        "raca_cor": "Raza/color registrada con categoría explícita NAO_DECLARADA (No Declarada).",
        "base_ceaf_qualquer_cv": "Indicador (0/1) de dispensación de al menos una terapia cardioprotectora en CEAF (Dapagliflozina, Sacubitril/Valsartán, Atorvastatina o Clopidogrel) en 2022-2023.",
        "base_upa_frequente_3p": "Indicador (0/1) de uso frecuente de UPA (>= 3 atenciones en 2022-2023).",
    },
}

METRICAS_GLOSSARIO_I18N: dict[str, dict[str, str]] = {
    "en": {
        "n_pacientes": "Number of unique patients in the stratum (INT64).",
        "n_obitos_cv_2425": "In-hospital deaths with primary CV diagnosis (I00-I99) in 2024-2025 (INT64).",
        "soma_gasto_base": "Sum of slice-specific expenditure in 2022-2023 (FLOAT64).",
        "soma_gasto_out": "Sum of slice-specific expenditure in 2024-2025 (FLOAT64).",
        "soma_gasto_base_cv": "Sum of total cardiovascular spending (I00-I99) in 2022-2023 (FLOAT64).",
        "soma_gasto_out_cv": "Sum of total cardiovascular spending (I00-I99) in 2024-2025 (FLOAT64).",
        "soma_gasto_sih_out": "Hospital component (sih_sp deduplicated by atendimento_id) of CV spending in 2024-2025 (FLOAT64).",
        "soma_gasto_sia_out": "Outpatient component (sia_*) of CV spending in 2024-2025 (FLOAT64).",
        "soma_meses_vivos": "Sum of observed alive person-months in 2024-2025 (censored at in-hospital death) (FLOAT64).",
        "n_int_cv_2425": "Unique CV hospital admissions (I00-I99) in 2024-2025 (INT64).",
        "n_diarias_uti_cv_2425": "ICU bed-days in CV hospital admissions (I00-I99) in 2024-2025 (INT64).",
        "p25_gasto_out": "25th percentile (Q1) of follow-up spending (2024-2025) in cell or exact marginal table.",
        "mediana_gasto_out": "Median (Q2) of follow-up spending (2024-2025) in cell or exact marginal table.",
        "p75_gasto_out": "75th percentile (Q3) of follow-up spending (2024-2025) in cell or exact marginal table.",
    },
    "es": {
        "n_pacientes": "Número de pacientes únicos en el estrato (INT64).",
        "n_obitos_cv_2425": "Defunciones intrahospitalarias con causa principal CV (I00-I99) en 2024-2025 (INT64).",
        "soma_gasto_base": "Suma del gasto específico del recorte clínico en 2022-2023 (FLOAT64).",
        "soma_gasto_out": "Suma del gasto específico del recorte clínico en 2024-2025 (FLOAT64).",
        "soma_gasto_base_cv": "Suma del gasto cardiovascular total (I00-I99) del subgrupo en 2022-2023 (FLOAT64).",
        "soma_gasto_out_cv": "Suma del gasto cardiovascular total (I00-I99) del subgrupo en 2024-2025 (FLOAT64).",
        "soma_gasto_sih_out": "Componente hospitalario (sih_sp deduplicado por atendimento_id) del gasto CV en 2024-2025 (FLOAT64).",
        "soma_gasto_sia_out": "Componente ambulatorio (sia_*) del gasto CV en 2024-2025 (FLOAT64).",
        "soma_meses_vivos": "Suma de meses vivos observados en 2024-2025 (censura por muerte intrahospitalaria) (FLOAT64).",
        "n_int_cv_2425": "Hospitalizaciones únicas CV (I00-I99) en 2024-2025 (INT64).",
        "n_diarias_uti_cv_2425": "Días de UCI en hospitalizaciones CV (I00-I99) en 2024-2025 (INT64).",
        "p25_gasto_out": "Percentil 25 (Q1) del gasto de seguimiento (2024-2025) en celda o margen exacto.",
        "mediana_gasto_out": "Mediana (Q2) del gasto de seguimiento (2024-2025) en celda o margen exacto.",
        "p75_gasto_out": "Percentil 75 (Q3) del gasto de seguimiento (2024-2025) en celda o margen exacto.",
    },
}

LIMITACOES_DECLARADAS_I18N: dict[str, list[str]] = {
    "en": [
        "Absence of Primary Health Care (APS / e-SUS / SISAB): Nexus links high-complexity SIA and SIH records without primary care clinic visits or Farmácia Popular data.",
        "Absence of the Mortality Information System (SIM): mortality captures exclusively in-hospital deaths in linked admissions; part of the follow-up spending drop (10.46% unlinked in baseline Top 5% vs. 3.41% in the remaining 95%) reflects out-of-hospital deaths.",
        "Geographic concentration in São Paulo: São Paulo accounts for 40.37% of patients in the full database (40.21% of the eligible cohort) and 34.61% of recorded SUS expenditure.",
        "CEAF Group 1A and 1B with vl_apres = 0: dispensings of Dapagliflozin (100% zeroed), Atorvastatin, and Clopidogrel record zero billed cost in SIA due to centralized Ministry of Health procurement rules, requiring external sensitivity valuation using the Health Price Bank (BPS).",
        "Unusable secondary diagnosis (cidsec): 100% null in SIA and 100% '0000' in SIH across 2022-2025; baseline comorbidities are longitudinally derived from primary diagnosis (cidpri) and specialized subsystems.",
        "Age attrition from the Nexus deterministic heuristic (alpha = 40): 39.2% reduction among adults aged 65+ due to deterministic linkage by postal code (CEP), birth date, and sex, plus exclusion of individuals without a unique CEP.",
        "Underreporting and coding error in race/skin color: NAO_DECLARADA is roughly three times more frequent in the Center-West, North, and Northeast than in the South and Southeast, and the AMARELA category shows atypical overrepresentation in specific states.",
        "MNAR mechanism in weight and height: 100% of anthropometric records belong to sia_am (CEAF) users and 0% to non-users, restricting BMI analysis to the sia_am subcohort.",
    ],
    "es": [
        "Ausencia de Atención Primaria de Salud (APS / e-SUS / SISAB): Nexus vincula SIA de alta complejidad y SIH pareados, sin consultas de atención primaria ni Farmácia Popular.",
        "Ausencia del Sistema de Información sobre Mortalidad (SIM): la variable de fallecimiento captura exclusivamente muertes intrahospitalarias en internaciones pareadas; parte de la caída de gasto (10,46% sin registro en Top 5% basal vs. 3,41% en el 95% restante) refleja muertes extrahospitalarias.",
        "Concentración geográfica en São Paulo: São Paulo concentra 40,37% de los pacientes de la base total (40,21% de la cohorte elegible) y 34,61% del gasto SUS registrado.",
        "Grupos 1A y 1B de CEAF con vl_apres = 0: dispensaciones de Dapagliflozina (100% en cero), Atorvastatina y Clopidogrel registran costo cero en SIA por compra centralizada del Ministerio de Salud, exigiendo sensibilidad de valoración externa con el Banco de Precios en Salud (BPS).",
        "Diagnóstico secundario inutilizable (cidsec): 100% nulo en SIA y 100% '0000' en SIH en 2022-2025; las comorbilidades basales se derivan longitudinalmente del diagnóstico principal (cidpri) y subsistemas específicos.",
        "Desgaste etario de la heurística Nexus (alpha = 40): reducción del 39,2% en adultos de 65+ años por el pareamiento determinístico basado en código postal (CEP), fecha de nacimiento y sexo, además de exclusión sin CEP único.",
        "Subregistro y error de codificación de raza/color: la categoría NAO_DECLARADA es cerca de tres veces más frecuente en Centro-Oeste, Norte y Nordeste que en Sur y Sudeste, y la categoría AMARELA presenta sobrerrepresentación atípica en estados específicos.",
        "Mecanismo MNAR en peso y talla: 100% de los registros antropométricos pertenecen a usuarios de sia_am (CEAF) y 0% a no usuarios, restringiendo el análisis de IMC a la subcohorte sia_am.",
    ],
}

TEXTOS: dict[str, dict[str, str]] = {
    "pt": {
        "page_title": "Study-a-thon 2026 | O Ponto Cego do Orçamento Cardíaco no SUS",
        "titulo_principal": "O Ponto Cego do Orçamento Cardíaco no SUS: Estamos Acompanhando os Pacientes Certos?",
        "label_idioma": "Idioma / Language",
        "help_idioma": "Alterna o idioma de exibição de todo o painel entre Português, English e Español.",
        "toggle_tema_escuro": "Tema escuro",
        "help_tema_escuro": "Alterna instantaneamente a aparência do painel entre modo escuro e modo claro.",
        "header_filtros": "Filtros Demográficos e Regionais",
        "btn_limpar_filtros": "Limpar filtros (Brasil)",
        "help_limpar_filtros": "Remove todas as seleções demográficas e regionais para visualizar novamente o total nacional.",
        "label_filtro_regiao": "Macrorregião de Residência",
        "help_filtro_regiao": "Filtra os pacientes pela macrorregião do município de residência. Deixe vazio para incluir todo o Brasil.",
        "label_filtro_uf": "UF de Residência",
        "help_filtro_uf": "Filtra por estado (UF) de residência do paciente. Quando uma macrorregião é marcada acima, lista apenas seus estados.",
        "label_filtro_faixa": "Faixa Etária",
        "help_filtro_faixa": "Filtra pela faixa de idade do paciente (adultos com 18 anos ou mais) no primeiro registro cardiometabólico observado.",
        "label_filtro_sexo": "Sexo",
        "help_filtro_sexo": "Filtra pelo sexo registrado no sistema de saúde (Masculino ou Feminino).",
        "label_filtro_raca": "Raça/Cor",
        "help_filtro_raca": "Filtra por raça/cor registrada nos atendimentos do SUS, permitindo avaliar desigualdades regionais e clínicas.",
        "caption_sidebar_dados": "Leitura exclusiva de dados/deploy/ via DuckDB e Parquet (< 1s). Filtros vazios representam todo o Brasil.",
        "popover_glossario": "Glossário pesquisável",
        "help_popover_glossario": "Abra este pop-up para pesquisar siglas, termos estatísticos e variáveis sem sair da visualização atual.",
        "label_busca_glossario_popup": "Pesquisar termo ou sigla",
        "placeholder_busca_glossario_popup": "Ex.: CEAF, OR, SIH, calibração...",
        "caption_termos_encontrados": "{n} termo(s) encontrado(s)",
        "label_recorte_principal": "Recorte Clínico Principal",
        "help_recorte_principal": "Alterna todo o painel entre: (1) Geral Cardiovascular (CIDs I00-I99), (2) Doença Isquêmica do Coração (I20-I25, como angina e infarto) e (3) Outras Doenças do Coração e Insuficiência Cardíaca (I30-I52 / I50).",
        "label_checkbox_i50": "Focar somente Insuficiência Cardíaca (CID-10 I50)",
        "help_checkbox_i50": "Restringe o recorte I30-I52 exclusivamente aos pacientes com diagnóstico de Insuficiência Cardíaca (CID-10 I50).",
        "titulo_recorte_i50": "Insuficiência Cardíaca (I50)",
        "nav_anterior_prefixo": "Anterior: {rotulo}",
        "nav_anterior_btn": "Anterior",
        "nav_anterior_help": "Voltar para {titulo}",
        "nav_proxima_prefixo": "Próxima: {rotulo}",
        "nav_proxima_btn": "Próxima",
        "nav_proxima_help": "Avançar para {titulo}",
        "nav_pagina_de": "Página {idx} de {total}: {rotulo}",
        "subtitulo_pagina_atual": "#### Página {idx} de {total}: {titulo}",
        "msg_erro_cubo_nao_encontrado": "Cubo analítico não encontrado em {path}. Execute python src/dashboard/gerar_cubo.py antes de iniciar o dashboard.",
        "msg_nenhum_paciente": "Nenhum paciente encontrado para a combinação de filtros atual.",
        "caption_escopo_documental_fixo": "**Escopo documental fixo:** referência metodológica e dicionário do estudo.",
        "pecot_prefixo": "Pergunta de Pesquisa (PECOT):",
        "pecot_codigo_cores": "Código de cores:",
        "pecot_pergunta_html": (
            'Em <span style="color: {cP}; font-weight: 600;">(P) adultos do SUS com doenças '
            'cardiometabólicas</span>, como '
            '<span style="color: {cE}; font-weight: 600;">(E) o acesso prévio à farmácia de alto '
            'custo (CEAF) e ao cuidado ambulatorial</span>, '
            '<span style="color: {cC}; font-weight: 600;">(C) em comparação a pacientes sem esse '
            'acompanhamento</span>, associam-se '
            '<span style="color: {cO}; font-weight: 600;">(O) ao risco de entrar nos 5% maiores '
            'gastos cardiovasculares, ao custo total e ao óbito hospitalar</span> '
            '<span style="color: {cT}; font-weight: 600;">(T) nos dois anos seguintes '
            '(2024-2025 vs. 2022-2023)</span>?'
        ),
        "compacto_bi": "bi",
        "compacto_mi": "mi",
        "compacto_mil": "mil",
        "nao_disponivel": "N/D",
        "nao_aplicavel": "N/A",
        "sim": "Sim",
        "nao": "Não",
        "sufixo_mes": "/mês",
        "ligacao_a": " a ",
        "box1_titulo": "O que queremos investigar?",
        "box1_caption": "Sob restrição orçamentária do SUS (EC nº 95 e LC nº 200), evitar internações cardiovasculares preveníveis libera orçamento finito para o cuidado ambulatorial oportuno.",
        "box2_titulo": "O que encontramos?",
        "box2_corpo": "No recorte ativo, **{reg} deixam o Top 5%**, com queda efetiva do gasto médio de **{gbase} para {gout}/paciente** (apenas {pers} persistem). Quase 60% do gasto futuro na coorte nacional ({pct_inc} no recorte atual; {n_inc} novos entrantes) vem de quem não estava no Top 5%, grupo com menor acesso prévio ao CEAF (OR = {or_ceaf}).",
        "box3_titulo": "O que isso significa na prática?",
        "box3_corpo": "Acompanhar apenas egressos caros atinge menos de 5% do gasto futuro. Buscar ativamente os **{n_inc} pacientes em risco** antes da UTI (sinais: UPA >= 3x, internação prévia e ausência no CEAF) e agilizar o acesso ao CEAF potencialmente evita internações graves e óbitos (economia potencial estimada de {econ} por caso evitado).",
        "caption_escopo_dinamico": "**Escopo dinâmico:** os indicadores e gráficos desta página atualizam conforme o Recorte Clínico e os Filtros Laterais.",
        "kpi1_label": "Pacientes no Recorte (2022-2025)",
        "kpi1_delta": "{pct} ativos em 2024-2025 ({ativos} / {total})",
        "kpi1_help": "Total de adultos vivos até 31/12/2023 que atendem aos filtros ativos. A linha inferior mostra a taxa de rastreabilidade: quantos voltaram a ter atendimento ambulatorial (SIA) ou internação (SIH) em 2024-2025.",
        "kpi2_label": "Saída do Top 5% vs. Novos Entrantes",
        "kpi2_value": "{pct} saíram",
        "kpi2_delta": "Persistência: {pers} ({n_pers}/{n_top5}) | Novos entrantes: {n_inc}",
        "kpi2_help": "Mostra a dinâmica do Top 5% (os 5% de maior gasto CV). Entre quem estava no Top 5% em 2022-2023, a maioria deixou o topo em 2024-2025 (regressão à média) com queda real do gasto médio (no Brasil: de R$ 19.806 para R$ 949/pac, mediana R$ 10, abaixo da média geral de R$ 2.001). Também informa quantos novos entrantes passaram a integrar o Top 5% no segundo biênio.",
        "kpi3_rotulo_exato": "Quantil exato",
        "kpi3_rotulo_ponderado": "Quantil ponderado",
        "kpi3_detalhe_geral": "Mediana {med} (IIQ {iiq}, {rot}) | {sih} SIH",
        "kpi3_detalhe_subgrupo": "CV total subgrupo: {cv} | Mediana recorte {med} ({rot})",
        "kpi3_label": "Gasto CV 2024-2025 ({recorte})",
        "kpi3_help": "Gasto total do SUS em 2024-2025 somando internações hospitalares (SIH) e atendimentos ambulatoriais de alta complexidade (SIA). A mediana mostra o gasto do paciente típico (50% gastam menos que esse valor) e o IIQ mostra a dispersão dos 50% centrais.",
        "kpi4_label": "Mortalidade CV Intra-Hosp. (2024-2025)",
        "kpi4_delta": "{obitos} óbitos / {total} pac | {aihs} AIHs por 100 pac",
        "kpi4_help": "Proporção de pacientes do recorte com óbito registrado durante internação cardiovascular no SIH/SUS em 2024-2025 (não inclui óbitos ocorridos fora do hospital). AIHs por 100 pac indica o volume de internações hospitalares a cada 100 pacientes.",
        "caption_resumo_kpis": "Recorte ativo: {recorte} | Top 5% basal: {n_top5} pacientes | Novos entrantes incidentes no Top 5% em 2024-2025: {n_inc} ({pct_inc} dos não-Top5 basais) | Diárias de UTI CV: {uti}",
        "subtitulo_pareto_composicao": "Concentração Pareto e Composição do Gasto (Hospitalar vs. Ambulatorial)",
        "info_pareto_composicao": (
            "**O que esses dois gráficos mostram na prática:**\n"
            "- **Concentração extrema:** uma minoria de **5% dos pacientes** concentra mais de **60%** de todo o gasto cardiovascular no SUS.\n"
            "- **Origem hospitalar:** a maior parte da conta futura nasce de internações hospitalares (barras azuis do SIH), e não do acompanhamento ambulatorial contínuo (SIA).\n"
            "- **Foco preventivo:** esses picos concentram-se em novos entrantes agudos que poderiam ser rastreados antes da internação."
        ),
        "grafico_pareto_vazio": "Curva de Pareto (sem dados disponíveis)",
        "grafico_pareto_titulo": "Curva de Pareto: {recorte} ({regiao})",
        "grafico_pareto_hover": "<b>{periodo}</b><br>Top %{{x}}% dos pacientes<br>Concentram %{{y:.1f}}% do gasto<extra></extra>",
        "grafico_pareto_igualdade": "Igualdade teórica",
        "grafico_pareto_anot_top5": "Top 5% = {pct}",
        "grafico_pareto_eixo_x": "Percentual acumulado de pacientes mais custosos (%)",
        "grafico_pareto_eixo_y": "Percentual acumulado do gasto (%)",
        "grafico_comp_vazio": "Composição Hospitalar vs. Ambulatorial",
        "grafico_comp_titulo": "Composição do Gasto CV (2024-2025): Hospitalar vs. Ambulatorial",
        "grafico_comp_sih_nome": "Hospitalar (SIH/SP deduplicado)",
        "grafico_comp_sih_txt": "{pct} SIH",
        "grafico_comp_sih_hover": "<b>%{x}</b><br>Gasto Hospitalar (SIH): R$ %{customdata[0]:,.2f}<br>Pacientes (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_sia_nome": "Ambulatorial (SIA alta complexidade)",
        "grafico_comp_sia_txt": "{pct} SIA",
        "grafico_comp_sia_hover": "<b>%{x}</b><br>Gasto Ambulatorial (SIA): R$ %{customdata[0]:,.2f}<br>Pacientes (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_eixo_y": "Gasto Cardiovascular 2024-2025 (R$ milhões)",
        "grafico_comp_eixo_x": "Trajetória Econômica (2022-2023 -> 2024-2025)",
        "grafico_traj_gasto_vazio": "Dinâmica das Trajetórias: Gasto Médio",
        "grafico_traj_gasto_titulo": "Regressão à Média e Transição: Gasto Médio CV por Paciente",
        "grafico_traj_gasto_base": "Linha de Base (2022-2023)",
        "grafico_traj_gasto_base_hover": "<b>%{x}</b><br>Base (2022-2023): R$ %{y:,.2f}/pac<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_seg": "Seguimento (2024-2025)",
        "grafico_traj_gasto_seg_hover": "<b>%{x}</b><br>Seguimento médio (2024-2025): R$ %{y:,.2f}/pac<br>Mediana exata CV: R$ %{customdata[1]:,.2f}/pac<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_eixo_y": "Gasto CV médio por paciente (R$)",
        "grafico_traj_gasto_eixo_x": "Trajetória Longitudinal",
        "grafico_traj_mort_vazio": "Mortalidade Intra-Hospitalar por Trajetória",
        "grafico_traj_mort_titulo": "Mortalidade Intra-Hospitalar CV (2024-2025) por Trajetória",
        "grafico_traj_mort_hover": "<b>%{x}</b><br>Mortalidade CV intra-hosp: %{y:.2f}%<br>Óbitos / Pacientes: %{customdata[0]:,} / %{customdata[1]:,}<br>Internações/paciente: %{customdata[2]:.2f}<extra></extra>",
        "grafico_traj_mort_eixo_y": "Mortalidade Intra-Hospitalar CV (%)",
        "grafico_traj_mort_eixo_x": "Trajetória Longitudinal",
        "grafico_anual_vazio": "Série Anual (sem dados)",
        "grafico_anual_titulo": "Série Anual (2022-2025): Concentração Pareto vs. Persistência ({recorte}, {regiao})",
        "grafico_anual_top10": "Concentração Top 10% (%)",
        "grafico_anual_top5": "Concentração Top 5% (%)",
        "grafico_anual_top1": "Concentração Top 1% (%)",
        "grafico_anual_pers": "Persistência Top 5% no ano seguinte (%)",
        "grafico_anual_pers_hover": "Ano origem: %{x}<br>Persistência no Top 5% no ano seguinte: %{y:.1f}%<extra></extra>",
        "grafico_anual_eixo_y": "Percentual (%)",
        "grafico_anual_eixo_x": "Ano de competência (2022 a 2025)",
        "grafico_eq_vazio": "Comparação por Estrato",
        "grafico_eq_ceaf_0": "Sem CEAF Cardioprotetor",
        "grafico_eq_ceaf_1": "Com CEAF Cardioprotetor",
        "grafico_eq_upa_0": "Menos de 3 UPAs (2022-2023)",
        "grafico_eq_upa_1": "Uso Frequente UPA >= 3",
        "grafico_eq_inc": "Entrada Incidente no Top 5% (%)",
        "grafico_eq_inc_hover": "<b>%{x}</b><br>Incidente Top 5%: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_mort": "Mortalidade Intra-Hospitalar CV (%)",
        "grafico_eq_mort_hover": "<b>%{x}</b><br>Mortalidade CV: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_titulo": "Risco Incidente no Top 5% e Mortalidade por {eixo}",
        "grafico_eq_eixo_y": "Taxa (%)",
        "grafico_uf_vazio": "Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Basal de CEAF",
        "grafico_uf_titulo": "Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Basal de CEAF (tamanho = raiz de N)",
        "grafico_uf_hover": "<b>%{customdata[0]}</b> (%{customdata[1]})<br>Pacientes: %{customdata[2]} (%{customdata[3]} da amostra)<br>Gasto Médio por Paciente: %{customdata[4]}<br>Gasto Bruto (2024-2025): %{customdata[5]}<br>Parcela Hospitalar (SIH): %{customdata[6]}<br>Cobertura Basal CEAF: %{customdata[7]}<br>Incidência Top 5%: %{customdata[8]}<br>Mortalidade CV: %{customdata[9]}<extra></extra>",
        "grafico_uf_media_gasto": "Média nacional ponderada: {valor}/pac",
        "grafico_uf_media_ceaf": "Média nacional CEAF: {valor}",
        "grafico_uf_eixo_x": "Cobertura Basal de CEAF Cardioprotetor (%)",
        "grafico_uf_eixo_y": "Gasto Cardiovascular Médio por Paciente (R$)",
        "grafico_uf_gasto_bruto": "R$ {valor} mi",
        "grafico_sim_cat1": "Economia Bruta (Gastos Evitados)",
        "grafico_sim_cat2": "Custo da Intervenção / Navegação",
        "grafico_sim_cat3": "Economia Líquida Estimada",
        "grafico_sim_hover": "<b>%{x}</b><br>Valor: %{text}<extra></extra>",
        "grafico_sim_titulo": "Balanço Financeiro Potencial Estimado (Cenário Simulado no SUS)",
        "grafico_sim_eixo_y": "Impacto Financeiro Potencial (R$ milhões)",
        "grafico_lit_cat1": "Persistência no Top 5% (%)",
        "grafico_lit_cat2": "Concentração de Gasto no Top 5% (%)",
        "grafico_lit_intl_nome": "Literatura Internacional (Wammes et al., 2018)",
        "grafico_lit_intl_txt1": "36,0% (faixa 24% a 48% com APS)",
        "grafico_lit_intl_cd1": "Ponto médio da faixa de 24% a 48% em redes com APS",
        "grafico_lit_intl_cd2": "Concentração de referência no Top 5% com APS",
        "grafico_lit_sus_nome": "Coorte SUS Nexus CV (SIA+SIH)",
        "grafico_lit_sus_txt1": "7,2% (sem APS)",
        "grafico_lit_sus_cd1": "Persistência bienal (7,17%) em alta complexidade (SIA+SIH sem APS)",
        "grafico_lit_sus_cd2": "Concentração do gasto CV (64,58%) no Top 5%",
        "grafico_lit_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
        "grafico_lit_titulo": "Coorte SUS (Nexus CV) vs. Benchmark Internacional (Wammes et al., 2018)",
        "grafico_lit_eixo_x": "Percentual (%)",
        "grafico_farm_cat1": "Dapagliflozina (I50): Piora / Top 5%",
        "grafico_farm_cat2": "Clopidogrel (I20-I25): Eventos / Top 5%",
        "grafico_farm_cat3": "Atorvastatina (I20-I25): Eventos / Top 5%",
        "grafico_farm_cat4": "Sacubitril/Vals. (I50): Óbito CV",
        "grafico_farm_cat5": "Sacubitril/Vals. (I50): Hosp. / Top 5%",
        "grafico_farm_trials_nome": "Ensaios Clínicos / Meta-análises (HR ou RR)",
        "grafico_farm_trials_txt1": "0,70 (com/sem DM2)",
        "grafico_farm_trials_txt3": "0,82 (faixa 0,78 a 0,85)",
        "grafico_farm_trials_cd1": "DAPA-HF (McMurray et al., NEJM 2019): piora de IC ou morte CV",
        "grafico_farm_trials_cd2": "CURE Trial (Yusuf et al., NEJM 2001): eventos CV maiores",
        "grafico_farm_trials_cd3": "CTT Collaboration (Lancet 2010): menor risco por mmol/L de LDL-C",
        "grafico_farm_trials_cd4": "PARADIGM-HF (McMurray et al., NEJM 2014): morte cardiovascular",
        "grafico_farm_trials_cd5": "PARADIGM-HF (McMurray et al., NEJM 2014): hospitalização por IC",
        "grafico_farm_sus_nome": "Coorte SUS Nexus (OR Overlap Weights ATO)",
        "grafico_farm_sus_txt1": "1,33 (inconclusivo; IC 0,80 a 2,19)",
        "grafico_farm_sus_txt2": "0,23 (IC 0,20 a 0,26)",
        "grafico_farm_sus_txt3": "0,88 (IC 0,79 a 0,98)",
        "grafico_farm_sus_txt4": "0,83 (IC 0,72 a 0,95)",
        "grafico_farm_sus_txt5": "0,80 (IC 0,71 a 0,89)",
        "grafico_farm_sus_cd1": "Subgrupo I50 + DM2 em 2022-23 (IC 95%: 0,80 a 2,19; p = 0,27, inconclusivo; 131 eventos; 0/49.193 sem DM2 no PCDT 22-23)",
        "grafico_farm_sus_cd2": "Subgrupo I20-I25 (Razão de Chances OR = 0,2259 para Top 5%; associação combinada ao seguimento)",
        "grafico_farm_sus_cd3": "Subgrupo I20-I25 (OR = 0,8792 para Top 5%; OR óbito CV = 0,8517)",
        "grafico_farm_sus_cd4": "Subgrupo I50 (OR = 0,8256 para óbito cardiovascular intra-hospitalar)",
        "grafico_farm_sus_cd5": "Subgrupo I50 (OR = 0,7968 para entrada/permanência no Top 5%)",
        "grafico_farm_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.3f}<br>%{customdata}<extra></extra>",
        "grafico_farm_titulo": "Farmacoeconomia no SUS vs. Ensaios Clínicos Pivô",
        "grafico_farm_nulidade": "Nulidade (1,0)",
        "grafico_farm_eixo_x": "Razão de Risco / Chance (HR, RR ou OR)",
        "p2_caption_escopo": "**Escopo dinâmico:** responde ao Recorte Clínico e aos Filtros Laterais.",
        "p2_subtitulo_dinamica": "Dinâmica das 4 Trajetórias: Gasto Médio e Mortalidade Intra-Hospitalar",
        "p2_info_trajetorias": (
            "**Saída do Top 5% vs. novos entrantes:**\n"
            "- **Alta renovação:** no recorte ativo, **{reg}** dos pacientes do Top 5% inicial saíram do grupo de maior custo (persistência de apenas **{pers}**).\n"
            "- **Queda real de gasto:** quem saiu reduziu o gasto médio de **{gbase}** para **{gout}/paciente** (mediana de **{med}**, abaixo da média geral de {gmedia}).\n"
            "- **Motor do custo futuro:** os novos entrantes concentram **{pct_inc}** do gasto no biênio seguinte e alta mortalidade intra-hospitalar."
        ),
        "tab_traj_col_traj": "Trajetória",
        "tab_traj_col_pac": "Pacientes (N)",
        "tab_traj_col_pct_coorte": "% Coorte",
        "tab_traj_col_gasto_base": "Gasto Médio Base CV",
        "tab_traj_col_gasto_out": "Gasto Médio 24-25 CV",
        "tab_traj_col_mediana": "Mediana CV 24-25",
        "tab_traj_col_pct_gasto": "% do Gasto 24-25",
        "tab_traj_col_obitos": "Óbitos CV (n)",
        "tab_traj_col_mort": "Mortalidade CV",
        "tab_traj_col_aihs": "AIHs / Pac",
        "p2_subtitulo_anual": "Evolução Anual (2022-2025) e Comparação por Perfil / Acesso ao CEAF",
        "p2_caption_serie_uf": "Nota de escopo da série anual: com filtros demográficos ou por UF ativos, a curva anual abaixo reflete o agregado Geral / Macrorregião ({regiao}).",
        "p2_label_eixo": "Eixo de comparação (risco incidente e mortalidade)",
        "p2_help_eixo": "Escolha qual dimensão demográfica ou assistencial comparar quanto à entrada no Top 5% e à mortalidade intra-hospitalar CV.",
        "p2_info_anual": (
            "**Leitura prática da série anual e dos perfis de risco:**\n"
            "- **Concentração estável:** todos os anos, o Top 5% concentra acima de **60%** dos gastos, mas poucos pacientes permanecem no topo de um ano para o outro.\n"
            "- **Sinais de alerta antes da internação:** pacientes sem acesso prévio ao CEAF ou com uso frequente de UPA (**>= 3 atendimentos**) têm maior risco de virar Top 5% e maior mortalidade hospitalar."
        ),
        "p3_caption_escopo": "**Escopo dinâmico:** acompanha o Recorte Clínico e os Filtros Laterais.",
        "p3_subtitulo": "Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Preventiva (CEAF)",
        "p3_info": (
            "**Destaques por estado (Gasto bruto vs. proporcionalidade):**\n"
            "- **Volume vs. gasto por paciente:** São Paulo lidera o gasto bruto (**R$ 310,1 milhões**, 40,2% da amostra), mas ocupa o **19º lugar** por paciente (**R$ 1.675**), apoiado por maior cobertura basal no CEAF (**29,6%**).\n"
            "- **Lacuna preventiva e custo hospitalar:** estados com menor cobertura no CEAF têm maior gasto proporcional e peso de internações (SIH), como **SC (R$ 3.183/pac; 5,7% CEAF)** e **RN (R$ 3.259/pac; 8,1% CEAF)** frente ao **CE (R$ 1.078/pac; 25,4% CEAF)**.\n"
            "- **Correlação entre os 27 estados:** maior cobertura no CEAF correlacionou-se a menor mortalidade cardiovascular (**Spearman rho = -0,3938, p = 0,0421**).\n"
            "- **Robustez nacional (460.627 adultos):** a proteção associada ao CEAF permaneceu consistente após ajuste por efeitos fixos das 27 UFs (**OR = 0,5546; p < 0,0001**), considerando diferenças estaduais de faturamento SIA/SIH."
        ),
        "p4_caption_escopo": "**Escopo dinâmico:** usa os dados reais do Recorte Clínico e dos Filtros Laterais selecionados.",
        "p4_subtitulo": "Simulador Interativo de Impacto Orçamentário no SUS (Cenários)",
        "p4_caption_como_usar": "Como usar os 4 controles: (1) selecione o grupo-alvo da estratégia, (2) ajuste a redução hipotética de novos entrantes no Top 5%, (3) defina o custo mensal da busca ativa/navegação por paciente e (4) escolha a duração do programa em meses. Para testar o cenário de maior retorno clínico-financeiro, selecione Doença Isquêmica (I20-I25) no topo e mantenha Alto risco: UPA frequente (>= 3) sem CEAF.",
        "p4_label_estrategia": "Estratégia de focalização do programa",
        "p4_help_estrategia": "Define qual subgrupo de pacientes sem histórico de Top 5% na base receberia acompanhamento ambulatorial ativo neste cenário simulado.",
        "p4_label_reducao": "Redução na entrada Top 5% (%)",
        "p4_help_reducao": "Percentual hipotético de novos casos extremos (entrantes no Top 5%) que seriam evitados com a estratégia preventiva.",
        "p4_label_custo": "Custo navegação (R$/pac/mês)",
        "p4_help_custo": "Custo mensal estimado por paciente acompanhado (busca ativa, consultas e vinculação ao tratamento no CEAF).",
        "p4_label_meses": "Duração do acompanhamento (meses)",
        "p4_help_meses": "Duração do programa preventivo simulado (em meses), usada para calcular o custo total do acompanhamento.",
        "p4_kpi1_titulo": "Público-Alvo Acompanhado",
        "p4_kpi1_delta": "{n} entrantes esperados sem intervenção",
        "p4_kpi1_help": "Total de pacientes elegíveis pelo critério escolhido no recorte atual e quantos novos casos Top 5% ocorreriam na ausência de intervenção.",
        "p4_kpi2_titulo": "Entrantes Top 5% Evitados",
        "p4_kpi2_delta": "{n} internações hospitalares evitáveis",
        "p4_kpi2_help": "Número estimado de pacientes que deixariam de entrar no Top 5% neste cenário simulado e o volume correspondente de internações (SIH) evitáveis.",
        "p4_kpi3_titulo": "Economia Bruta vs. Custo",
        "p4_kpi3_delta": "Custo programa: {custo} (ROI {roi}x)",
        "p4_kpi3_help": "Economia potencial estimada em gastos evitados antes de descontar o custo do acompanhamento, frente ao investimento total simulado e ao retorno (ROI).",
        "p4_kpi4_titulo": "Economia Líquida Estimada",
        "p4_kpi4_delta": "Ponto de equilíbrio: {eq}/pac/mês",
        "p4_kpi4_help": "Diferença entre a economia potencial estimada e o custo total do programa neste cenário simulado. O ponto de equilíbrio é o valor máximo por paciente/mês para o programa se pagar.",
        "p4_info_economia": (
            "**Como ler a Economia Líquida Estimada (cenário simulado):**\n"
            "- **Ganho por caso evitado:** cada entrada no Top 5% evitada gera economia potencial estimada de **{inc}** no biênio.\n"
            "- **Custo sobre toda a busca ativa:** a despesa do acompanhamento incide sobre todos os **{alvo} pacientes** monitorados.\n"
            "- **Regra de viabilidade:** sempre que o custo simulado (**{custo_mes}/pac/mês**) supera o ponto de equilíbrio (**{eq}/pac/mês**), o saldo líquido fica negativo, reforçando a importância de priorizar grupos de maior risco."
        ),
        "p4_expander_s6": "Referência Oficial S6: Cenários Nacionais (BIA e Sensibilidade BPS)",
        "p4_caption_escopo_s6": "**Escopo fixo nacional** (coorte completa de 460.627 adultos; não se altera pelos filtros laterais).",
        "p4_caption_base_s6": "Linha de base nacional (21.380 entrantes incidentes): gasto médio de {g_inc} vs. {g_est} no estável (economia potencial estimada de {econ} por caso evitado nos cenários simulados).",
        "p4_subtitulo_bia": "**Cenários Oficiais Simulados (BIA: Redução de Entrada Incidente)**",
        "p4_subtitulo_bps": "**Sensibilidade Externa BPS / CONITEC (Dapagliflozina vl_apres = 0)**",
        "p5_info_escopo": "**Escopo fixo nacional:** estes modelos estatísticos ajustados e comparações com a literatura foram estimados sobre a coorte nacional completa (n = 460.627) e não variam com os filtros laterais.",
        "p5_subheader": "Evidências Estatísticas Ajustadas e Literatura Científica",
        "p5_info_aguardando": "Aguardando publicação de dados/deploy/resultados_estatisticos.json pelo módulo analítico (src/analytics/). Assim que o arquivo for copiado para dados/deploy/, esta seção exibirá automaticamente os testes de especificação (Teste de Park Modificado, Pregibon, AUC-ROC, Brier) e as estimativas do Logit Multinomial, Modelo em Duas Partes e análises estratificadas em I20-I25 e I50.",
        "p5_info_sem_chaves": "Arquivo resultados_estatisticos.json carregado, mas sem chaves padrão de especificação ou modelos. Verifique o esquema esperado em dados/deploy/resultados_estatisticos.json.",
        "p5_subtitulo_lit": "### Comparação dos Principais Achados com a Literatura Científica",
        "p5_caption_lit": "Síntese estruturada entre benchmarks internacionais e nacionais (concentração no Top 5%, regressão à média, predição e calibração de entrada incidente, ensaios clínicos pivô, seguimento clínico e restrição fiscal) e os resultados da coorte SUS Nexus.",
        "p5_info_lit_1": (
            "**Como ler (Concentração e Persistência):**\n"
            "- **Concentração no topo:** na alta complexidade do SUS (SIA+SIH, sem Atenção Primária), o Top 5% concentra **64,6%** do gasto (vs. ~55% em Wammes et al., 2018).\n"
            "- **Menor persistência bienal:** apenas **7,2%** seguem no Top 5% (vs. 24% a 48% na literatura), pois picos hospitalares agudos tendem a regredir à média."
        ),
        "p5_info_lit_2": (
            "**Como ler (Farmacoeconomia vs. Ensaios Pivô):**\n"
            "- **Regra visual:** valores **abaixo de 1,0** (à esquerda da linha tracejada) indicam menor risco observado; quando o IC 95% cruza **1,0**, o resultado é **inconclusivo**.\n"
            "- **Alinhamento clínico:** **Sacubitril/Valsartana (I50)** e **Atorvastatina (I20-I25)** convergem diretamente com os ensaios PARADIGM-HF e CTT.\n"
            "- **Efeito combinado:** **Clopidogrel (I20-I25)** soma a proteção do fármaco ao vínculo ambulatorial contínuo (vs. ensaio CURE).\n"
            "- **Por que Dapagliflozina (1,33; IC 0,80 a 2,19; p = 0,27) é inconclusiva:** ao contrário do CEAF agregado (**OR = 0,51**), em 2022-2023 o protocolo limitou a dispensação a diabéticos (0/49.193 sem DM2), deixando amostra pequena em IC+DM2 (4.223 pacientes; 131 eventos) e forte expansão para 118,5 mil usuários em 2024-2025 no grupo controle."
        ),
        "p5_exp_spec": "Detalhamento Técnico: Especificação e Validação ({n})",
        "p5_cap_spec": "Testes formais de especificação empírica: Park Modificado, Pregibon, holdout 70/30 (AUC-ROC = poder de discriminação; Brier = precisão probabilística) e equilíbrio SMD entre grupos (IPTW/ATO).",
        "p5_exp_m1_m2": "Detalhamento Técnico: Logit e Modelo em Duas Partes ({n})",
        "p5_cap_m1_m2": "Efeitos marginais médios (AME, variação em pontos percentuais), razões de chance (OR, abaixo de 1 indica menor risco observado) e diferenças ajustadas em reais via Two-Part G-computation.",
        "p5_exp_m3": "Detalhamento Técnico: Subgrupos I20-I25 e I50 ({n})",
        "p5_cap_m3": "Farmacoeconomia observacional estratificada por indicação clínica (I20-I25 e I50) comparando modelo multivariado, IPTW e Overlap Weights (ATO) para equilibrar gravidade basal.",
        "p5_exp_sens": "Detalhamento Técnico: Sensibilidades S1-S6 ({n})",
        "p5_cap_sens": "Sensibilidades obrigatórias S1-S6: custo por mês vivo, sobreviventes, rastreáveis 24-25, 14 grupos + diálise, IMC (MNAR), BIA e BPS.",
        "res_ceaf_nacional": "na coorte nacional, apenas {pct} dos entrantes retiravam medicamentos cardioprotetores no CEAF (farmácia de alto custo do SUS) na base",
        "res_ceaf_recorte": "apenas {pct} retiravam medicamentos cardioprotetores no CEAF (farmácia de alto custo do SUS) na linha de base",
        "res_c1_titulo": "1. Saída do Top 5%, Queda Real do Gasto e Novos Entrantes",
        "res_c1_destaque": "{reg} deixam o Top 5% | Gasto médio cai de {gbase} para {gout}/pac",
        "res_c1_corpo": "Apenas {pers} persistem no Top 5% entre biênios. Quem sai do topo tem queda efetiva no gasto médio de {gbase} para {gout}/paciente (mediana {med}, abaixo da média geral de {gmedia}), mostrando retorno real ao baixo custo. Já os {n_inc} novos entrantes respondem por {pct_inc} do gasto CV em 2024-2025 ({soma_inc}), e {ceaf_obs}.",
        "res_c1_rodape": "Olhar apenas para o gasto passado perde a grande maioria dos próximos casos graves.",
        "res_txt_clop": "Clopidogrel em I20-I25 associou-se a menor chance (OR = Razão de Chances) de entrar no Top 5% (OR = {or_top5}), menor chance de óbito CV (OR = {or_obt}) e menor gasto ({gasto})",
        "res_txt_sacub": "Sacubitril/Valsartana em I50 associou-se a menor chance de entrar no Top 5% (OR = {or_top5}) e menor chance de óbito CV (OR = {or_obt})",
        "res_c2_destaque_ic": "Sacubitril (I50): OR {or_sacub} | Clopidogrel (I20-I25): OR {or_clop}",
        "res_c2_corpo_ic": "No foco {sub} (grupos comparáveis na ponderação ATO), {sacub}. Em paralelo, {clop}.",
        "res_c2_destaque_geral": "Clopidogrel (I20-I25): OR {or_clop} | Sacubitril (I50): OR {or_sacub}",
        "res_c2_corpo_geral": "Em subgrupos clinicamente comparáveis (ponderação ATO): {clop}. Além disso, {sacub}.",
        "res_c2_titulo": "2. Associações Clínico-Econômicas no Mundo Real",
        "res_c2_rodape": "O uso de terapia cardioprotetora no CEAF associou-se a menor risco de desfecho crítico e menor pressão hospitalar.",
        "res_c3_titulo": "3. Tradução Prática para o SUS",
        "res_c3_destaque": "Rastrear risco antes da 1ª internação de alto custo",
        "res_c3_corpo": "Em vez de acompanhar apenas quem já gastou muito, equipes podem priorizar os {n_inc} pacientes com maior risco de novo pico ({taxa} dos não-Top5 do recorte) por sinais prévios: UPA >= 3x, internação hospitalar prévia (SIH), IC/isquemia/doença renal e ausência no CEAF (economia potencial estimada de {econ} por caso evitado nos cenários simulados).",
        "res_c3_rodape": "Navegação ambulatorial oportuna pode ajudar a prevenir reinternações de alta complexidade.",
        "econ_c1_titulo": "1. Acesso CEAF e Subgrupos Homogêneos",
        "econ_c1_destaque": "Overlap Weights (ATO): max SMD = {smd}",
        "econ_c1_corpo": "Equilíbrio exato entre perfis clínicos (desequilíbrio SMD basal até {smd_antes} zerado para {smd}; 100% < 0,10). Clopidogrel em I20-I25 associou-se a menor chance (OR = {or_clop_top5} para Top 5%, OR = {or_clop_obt} para óbito CV) e menor gasto ({gasto_clop}). Sacubitril/Valsartana em I50 associou-se a OR = {or_sacub_top5} (Top 5%) e OR = {or_sacub_obt} (óbito CV).",
        "econ_c1_rodape": "Comparação por indicação clínica atenua viés de gravidade.",
        "econ_c2_titulo": "2. Rigor Econométrico Validado Empiricamente",
        "econ_c2_destaque": "Park lambda = {lam} ({fam}) | AUC-ROC = {auc}",
        "econ_c2_corpo": "Two-Part GLM validado pelo Teste de Park Modificado (lambda = {lam}, {fam_full}, erro-padrão por UF) e Pregibon (eta^2 = {eta2}, p {p_preg}). Na predição de risco (holdout 70/30), obteve AUC-ROC = {auc} e Brier = {brier}: na calibração por decis, o risco observado cresce {razao} vezes do 1º decil ({d1}) ao 10º decil ({d10}, frente a {pred10} predito).",
        "econ_c2_rodape": "Zero vazamento temporal: preditores de 2022-2023 e desfechos de 2024-2025.",
        "econ_c3_titulo": "3. Consistência nas 6 Sensibilidades (S1-S6)",
        "econ_c3_destaque": "Rastreáveis 24-25: {pct_rast} (n = {n_s3})",
        "econ_c3_corpo": "Resultados mantidos após censura por óbito (S1 custo/mês vivo; S2 sobreviventes n = {n_s2}, regressão {reg_s2}), subamostra rastreável (S3: {pct_rast}, persistência {pers_s3}), 14 grupos + diálise (S4), IMC sem imputação (S5 MNAR) e BIA/BPS (S6).",
        "econ_c3_rodape": "Explore todas as 25 checagens e 127 estimativas nas abas técnicas abaixo.",
        "bia_col_red": "Redução Incidente Top 5%",
        "bia_col_evit": "Entrantes Evitados (N)",
        "bia_col_bruta": "Economia Bruta (R$)",
        "bia_col_liq": "Economia Líquida vs. Estável (R$)",
        "bia_col_pct": "% do Gasto CV 24-25",
        "bps_col_cen": "Cenário de Preço (Dapagliflozina 1A)",
        "bps_col_mensal": "Custo Mensal (R$)",
        "bps_col_imp_base": "Imputado Base 22-23 (R$)",
        "bps_col_imp_seg": "Imputado Seg. 24-25 (R$)",
        "bps_col_imp_ic": "Imputado IC I50 24-25 (R$)",
        "bps_col_acres": "Acréscimo sobre CV Nativo",
        "bps_col_ref": "Referência Externa",
        "spec_col_mod": "Modelo / Etapa",
        "spec_col_teste": "Teste / Métrica",
        "spec_col_est": "Estatística",
        "spec_col_p": "p-valor",
        "spec_col_interp": "Interpretação",
        "mod_col_sub": "Modelo / Subgrupo",
        "mod_col_var": "Variável / Contraste",
        "mod_col_est": "Estimativa",
        "mod_col_ic": "IC 95%",
        "mod_col_p": "p-valor",
        "mod_col_obs": "Observação",
        "prefix_m1": "Modelo 1",
        "prefix_m2": "Modelo 2",
        "prefix_subgrupo": "Subgrupo ",
        "prefix_sensibilidade": "Sensibilidade ",
        "spec_p1_metrica": "Parte 1 Logit (Prob. Gasto > 0)",
        "spec_p1_est": "AUC-ROC {auc} | Brier {brier} | Pseudo-R2 {r2}",
        "spec_p1_interp": "N = {n} ({ev} com gasto > 0)",
        "spec_park_metrica": "Teste de Park Modificado",
        "spec_park_est": "lambda = {lam} (EP {se}; IC 95%: {ic})",
        "spec_park_interp": "Família selecionada: {fam} (cluster UF)",
        "spec_preg_metrica": "Teste de Pregibon (Link Log)",
        "spec_preg_est": "eta^2 = {eta} (z = {z})",
        "spec_preg_interp": "Diagnóstico de especificação da função de ligação log na Parte 2 GLM",
        "spec_m1a_mod": "Modelo 1a: Logit Multinomial (4 Trajetórias)",
        "spec_m1a_met": "Ajuste Global e Convergência",
        "spec_m1a_est": "Pseudo-R2 {r2} | AIC {aic}",
        "spec_m1a_interp": "N = {n}, {cl} clusters UF, convergência = {conv}",
        "mod_m1a_sub": "Modelo 1a: Logit Multinomial (AME)",
        "mod_m1a_cls_inc": "Incidente Novo Top 5%",
        "mod_m1a_cls_pers": "Persistente Top 5%",
        "mod_m1a_obs": "EP cluster UF = {se} p.p.",
        "spec_m1b_holdout_mod": "Modelo 1b: Logit Entrada Top 5% (Holdout 70/30)",
        "spec_m1b_holdout_met": "AUC-ROC e Brier Score (Teste)",
        "spec_m1b_holdout_est": "AUC-ROC {auc} | Brier Score {brier}",
        "spec_m1b_holdout_interp": "Teste N = {n} ({ev} incidentes); Treino AUC {auc_tr}",
        "spec_m1b_sob_mod": "Modelo 1b: Logit Entrada Top 5% (Sob Risco)",
        "spec_m1b_sob_met": "Discriminação In-Sample e EPV",
        "spec_m1b_sob_est": "AUC-ROC {auc} | Brier {brier} | EPV {epv}",
        "spec_m1b_sob_interp": "N = {n} não-Top5 basais ({ev} eventos)",
        "mod_m1b_sub": "Modelo 1b: Logit Binário Entrada Top 5%",
        "mod_m1b_obs_or": "OR ajustada (cluster UF)",
        "spec_m2_mod": "Modelo 2: Two-Part Gasto CV",
        "spec_m2_p2_met": "Parte 2 GLM Log",
        "spec_m2_p2_est": "Deviance {dev} | AIC {aic}",
        "spec_m2_p2_interp": "{fam} sobre N = {n} positivos (Krinsky-Robb 200 sims)",
        "mod_m2_sub": "Modelo 2: Two-Part G-computation (R$)",
        "mod_m2_obs": "Exposto {exp} vs. Não exp. {nexp}",
        "sg_i20_i25": "Subgrupo I20-I25 (Doença Isquêmica)",
        "sg_i50": "Subgrupo I50 (Insuficiência Cardíaca)",
        "drug_clopid": "Clopidogrel (CEAF)",
        "drug_atorva": "Atorvastatina (CEAF)",
        "drug_sacub": "Sacubitril/Valsartana (CEAF)",
        "drug_dapa": "Dapagliflozina (IC+DM2)",
        "spec_m3_mod": "Modelo 3: {sg}",
        "spec_m3_met": "Logits Multivariados (Top 5% e Óbito CV)",
        "spec_m3_est": "AUC Top5% {auc_ent} | AUC Óbito {auc_obt}",
        "spec_m3_interp": "N total = {n}; Óbitos CV = {obt} ({taxa})",
        "spec_m3_ps_mod": "Modelo 3: {sg} - {drug}",
        "spec_m3_ps_met": "Propensity Score e Balanço (IPTW / ATO)",
        "spec_m3_ps_est": "AUC PS {auc} | SMD max antes {antes} -> IPTW {iptw} / ATO {ato}",
        "spec_m3_ps_suporte": " | Suporte comum IC+DM2 (base_dm=1)",
        "spec_m3_ps_interp": "N = {n} ({trat} tratados); ATO {pct} SMD < 0,10{nota}",
        "mod_m3_ent_mv": "{drug} | Entrada Top 5% (Multivariado)",
        "mod_m3_ent_mv_obs": "N sob risco = {n}",
        "mod_m3_obt_mv": "{drug} | Óbito Hosp. CV (Multivariado)",
        "mod_m3_tp_mv": "{drug} | Gasto CV Two-Part (Multivariado)",
        "mod_m3_obs_suporte": "Suporte comum IC+DM2 (n=4.223)",
        "mod_m3_ent_met": "{drug} | Entrada Top 5% ({met})",
        "mod_m3_obt_met": "{drug} | Óbito Hosp. CV ({met})",
        "mod_m3_tp_met": "{drug} | Gasto CV Two-Part ({met})",
        "sens_s1_lbl": "S1: Custo por Mês Vivo (2024-2025)",
        "sens_s2_lbl": "S2: Subamostra Sobreviventes (n=443.135)",
        "sens_s3_lbl": "S3: Subamostra Rastreável 24-25 (n=443.302)",
        "sens_s4a_lbl": "S4a: 14 Grupos Cardiometabólicos",
        "sens_s4b_lbl": "S4b: Gasto CV + Diálise (sia_at)",
        "spec_sens_met": "Park Modificado e Parte 1 AUC",
        "spec_sens_est": "lambda = {lam} | AUC {auc}",
        "mod_sens_sub": "Sensibilidade {lbl}",
        "mod_sens_s2_sub": "Sensibilidade S2: Subamostra Sobreviventes",
        "mod_sens_s2_var": "Taxa de Persistência Top 5% sem óbitos",
        "mod_sens_s2_obs": "Regressão à média: {reg} (n={n})",
        "mod_sens_s3_sub": "Sensibilidade S3: Subamostra Rastreável",
        "mod_sens_s3_var": "Taxa de Persistência Top 5% (ativos 24-25)",
        "spec_s5_mod": "S5: Subcoorte IMC (sia_am MNAR)",
        "spec_s5_met": "Park Modificado e AUC-ROC",
        "spec_s5_est": "lambda = {lam} | AUC Top5% {auc_ent} | AUC Óbito {auc_obt}",
        "spec_s5_interp": "{fam} | n = {n} (sem imputação)",
        "mod_sens_s5_sub": "Sensibilidade S5: Subcoorte IMC (MNAR sia_am)",
        "mod_sens_s5_obs": "n = {n} usuários sia_am",
        "mod_sens_s6_bia_sub": "Sensibilidade S6: Impacto Orçamentário (BIA)",
        "mod_sens_s6_bia_var": "Redução {red} nos incidentes Top 5%",
        "mod_sens_s6_bia_ic": "Bruta: {bruta}",
        "mod_sens_s6_bia_obs": "{evit} evitados ({pct} do gasto CV)",
        "mod_sens_s6_bps_sub": "Sensibilidade S6: Valoração BPS Dapagliflozina (1A)",
        "mod_sens_s6_bps_var": "{cen} ({mensal}/mês)",
        "mod_sens_s6_bps_ic": "IC I50: {ic_val}",
        "mod_sens_s6_bps_obs": "{acr} sobre CV nativo ({ref})",
        "p6_caption_escopo": "**Referência metodológica e dicionário do estudo (escopo documental fixo).**",
        "ctx_expander_titulo": "Contexto Fiscal, Hipóteses Iniciais (H1 e H2) e Pergunta de Pesquisa (PECOT)",
        "ctx_subtitulo": "Contexto Fiscal, Hipóteses Iniciais (H1 e H2) e Pergunta de Pesquisa (PECOT)",
        "ctx_restricao_titulo": "**Restrição Fiscal do SUS e Origem da Dúvida**",
        "ctx_restricao_b1": "- **Restrição orçamentária:** Sob o Teto de Gastos (EC nº 95/2016) e o Novo Arcabouço Fiscal (LC nº 200/2023), a compressão do crescimento real das despesas primárias torna prioritário evitar internações cardiovasculares preveníveis, liberando orçamento finito para cuidado ambulatorial oportuno (custo de oportunidade orçamentário).",
        "ctx_restricao_b2": "- **Dúvida inicial:** Focar o orçamento apenas em quem já está no Top 5% de gasto hoje (foto estática) resolve o custo futuro, ou o gasto do próximo biênio vem de novos casos agudos que hoje estão sem proteção ambulatorial?",
        "ctx_hipoteses_titulo": "**Hipóteses Iniciais (H1 e H2)**",
        "ctx_h1": "- **H1 (Regressão à média):** A maioria do Top 5% atual é transitória; a maior fração do gasto futuro nasce de novos entrantes incidentes vindos dos 95% de menor custo.",
        "ctx_h2": "- **H2 (Sinal de acesso ao CEAF):** A adesão a medicamentos cardiovasculares do CEAF (farmácia de alto custo do SUS) associa-se a menor risco de internações extremas (SIH) e de óbito intra-hospitalar nos estratos coronariano (`I20-I25`) e insuficiência cardíaca (`I50`).",
        "ctx_pecot_titulo": "**Pergunta de Pesquisa (PECOT)**",
        "conc_subtitulo": "Conclusão e Benefícios da Metodologia Nexus",
        "conc_sintese_titulo": "**Síntese dos Achados Clínicos e Econômicos**",
        "conc_sintese_md": "- A maioria dos pacientes no Top 5% de gasto cardiovascular em `2022-2023` deixa esse patamar no biênio seguinte, enquanto a maior parcela do custo futuro provém de novos entrantes agudos.\n- O acompanhamento ambulatorial prévio e a adesão a medicamentos cardioprotetores no CEAF (farmácia de alto custo do SUS) associam-se a menor risco de internações extremas e menor mortalidade intra-hospitalar nos estratos coronariano (`I20-I25`) e de insuficiência cardíaca (`I50`).",
        "conc_beneficios_titulo": "**Benefícios da Metodologia Nexus para o Estudo**",
        "conc_beneficios_md": "- **Integração longitudinal com privacidade (LGPD):** sem identificação pessoal, o pareamento determinístico longitudinal ligou internações hospitalares (SIH) e medicamentos de alto custo e atendimentos ambulatoriais (SIA) do mesmo adulto ao longo de 4 anos (`2022 a 2025`).\n- **Visão de trajetória impossível em tabelas isoladas:** esse encadeamento permitiu diferenciar quem permanece com gasto elevado de quem entra de forma aguda no Top 5%, superando a limitação de tabelas administrativas anuais isoladas do SUS.",
        "met_expander_titulo": "Metodologia Geral e Base de Dados Nexus",
        "met_p1_titulo": "**1) Base de Dados e Benefícios da Metodologia Nexus**",
        "met_p1_md": "- **Fonte e Citação Obrigatória:** {citacao}.\n- **Pareamento Longitudinal:** a metodologia Nexus Cardiometabólico integra, por pareamento determinístico longitudinal e sem identificação pessoal (em conformidade com a LGPD), as internações hospitalares (**SIH**) e os medicamentos de alto custo e atendimentos ambulatoriais (**SIA**) do mesmo adulto ao longo de 4 anos (`2022 a 2025`), compondo a coorte de **460.627 adultos** (18 anos ou mais) ativos no biênio `2022-2023` e vivos em `31/12/2023`.\n- **Benefício Analítico Decisivo:** ao acompanhar o percurso do mesmo paciente entre ambulatório, farmácia especializada e hospital ao longo de 4 anos, a metodologia Nexus permitiu diferenciar quem permanece caro de quem entra de forma aguda no Top 5%, além de relacionar o uso prévio de terapia ambulatorial ao desfecho hospitalar futuro, algo impossível em tabelas administrativas anuais isoladas.",
        "met_p2_titulo": "**2) Tratamento dos Dados e Higiene Temporal**",
        "met_p2_md": "- **Deduplicação Hospitalar (`sih_sp`):** cada internação é agrupada por episódio único (`atendimento_id`), evitando contar atos hospitalares multiplicados em média **21,7 vezes** por AIH.\n- **Separação Temporal Estrita (`dt_atend`):** todas as variáveis clínicas, assistenciais e de acesso a medicamentos vêm exclusivamente da janela basal (`2022-2023`), separadas dos desfechos prospectivos (`2024-2025`).\n- **Controle de Viés de Tempo Imortal:** exclusão de **6.348 óbitos** intra-hospitalares ocorridos até `31/12/2023` na linha de base.\n- **Guarda Programática Anti-Leakage e LGPD:** validação automática com **67 checagens `assert`** garantindo zero vazamento futuro e zero reidentificação individual, operando no painel apenas sobre o cubo agregado anônimo de **1,69 MB** em `dados/deploy/`.",
        "met_p3_titulo": "**3) Estratégia Estatística (3 Pilares)**",
        "met_p3_md": "- **Pilar 1 (Regressão Logística de Trajetórias e Risco):** Logit Multinomial para comparar as quatro trajetórias econômicas e Logit Binário com validação fora da amostra (`70/30`), avaliado por `AUC-ROC`, Escore de Brier e calibração por decis.\n- **Pilar 2 (Modelo em Duas Partes para Gastos):** combina Logit (probabilidade de ter gasto maior que zero) e GLM Gamma/log (intensidade de gasto entre quem teve custo positivo), tratando o excesso de zeros e a forte assimetria de custos em saúde.\n- **Pilar 3 (Estratificação Clínica e *Overlap Weights*):** avaliação separada dentro dos subgrupos de Doença Isquêmica (`I20-I25`) e Insuficiência Cardíaca (`I50`), usando ponderação *Overlap Weights* (ATO) para equilibrar características basais observadas. Todos os achados representam **associação observacional**, sem caráter experimental.",
        "lim_expander_titulo": "Limitações Estruturais dos Dados (SIH/SIA e Nexus)",
        "lim_intro": "A leitura dos resultados deve considerar as seguintes fronteiras estruturais dos sistemas administrativos do SUS (`SIH` e `SIA`) e da construção do recorte Nexus:",
        "lim_info_uf": (
            "**Nota sobre heterogeneidade estadual (27 UFs):**\n"
            "- **Tamanho amostral desigual:** estados menos populosos possuem menor número de pacientes observados e maior variabilidade estatística.\n"
            "- **Regras de faturamento SIA/SIH:** existem diferenças operacionais estaduais de registro entre autorizações ambulatoriais (`SIA/APAC`) e internações (`SIH`), exigindo cautela ao comparar taxas brutas entre estados."
        ),
        "dl_subtitulo": "Documentos Oficiais para Download (PDF)",
        "dl_artigo_titulo": "Artigo Científico Completo (Entrega A)",
        "dl_artigo_desc": "Estudo completo aderente às diretrizes RECORD/STROBE e ISPOR (16 páginas), com modelagem econométrica, sensibilidades S1 a S6 e referências verificadas.",
        "dl_artigo_btn": "Baixar Artigo Científico (PDF)",
        "dl_artigo_indisp": "Arquivo PDF do artigo não encontrado no diretório docs/.",
        "dl_poster_titulo": "Pôster Científico A0 (Entrega A)",
        "dl_poster_desc": "Síntese visual vetorial em formato A0 retrato (841 x 1.189 mm) com pergunta PECOT colorida, 4 KPIs, 3 figuras e QR Code do dashboard.",
        "dl_poster_btn": "Baixar Pôster Científico A0 (PDF)",
        "dl_poster_indisp": "Arquivo PDF do pôster não encontrado no diretório reports/poster/.",
        "glos_expander_titulo": "Glossário Pesquisável de Termos, Siglas e Variáveis",
        "glos_label_busca": "Pesquisar no glossário",
        "glos_placeholder_busca": "Digite uma sigla, indicador ou variável...",
        "glos_caption_count": "{n} termo(s) encontrado(s) no glossário (de {total} cadastrados).",
        "glos_col_cat": "Categoria",
        "glos_col_termo": "Termo / Sigla",
        "glos_col_exp": "Explicação",
        "glos_cat_dim": "Dimensão do Cubo",
        "glos_cat_met": "Métrica do Cubo",
    },
    "en": {
        "page_title": "Study-a-thon 2026 | The Blind Spot in the SUS Cardiac Budget",
        "titulo_principal": "The Blind Spot in the SUS Cardiac Budget: Are We Tracking the Right Patients?",
        "label_idioma": "Language / Idioma",
        "help_idioma": "Switches the entire dashboard language between Português, English, and Español.",
        "toggle_tema_escuro": "Dark theme",
        "help_tema_escuro": "Instantly toggles the dashboard appearance between dark mode and light mode.",
        "header_filtros": "Demographic and Regional Filters",
        "btn_limpar_filtros": "Reset filters (Brazil)",
        "help_limpar_filtros": "Clears all demographic and regional selections to view the full national cohort again.",
        "label_filtro_regiao": "Macroregion of Residence",
        "help_filtro_regiao": "Filters patients by residential macroregion. Leave empty to include all of Brazil.",
        "label_filtro_uf": "State of Residence (UF)",
        "help_filtro_uf": "Filters by patient state of residence (UF). When a macroregion is selected above, lists only its states.",
        "label_filtro_faixa": "Age Group",
        "help_filtro_faixa": "Filters by patient age group (adults aged 18+) at the first recorded cardiometabolic encounter.",
        "label_filtro_sexo": "Sex",
        "help_filtro_sexo": "Filters by recorded sex in the health system (Female or Male).",
        "label_filtro_raca": "Race/Skin Color",
        "help_filtro_raca": "Filters by recorded race/skin color across SUS encounters, supporting equity analyses.",
        "caption_sidebar_dados": "Reads exclusively from dados/deploy/ via DuckDB and Parquet (< 1s). Empty filters represent all of Brazil.",
        "popover_glossario": "Searchable glossary",
        "help_popover_glossario": "Open this pop-up to search acronyms, statistical terms, and variables without leaving the current view.",
        "label_busca_glossario_popup": "Search term or acronym",
        "placeholder_busca_glossario_popup": "E.g.: CEAF, OR, SIH, calibration...",
        "caption_termos_encontrados": "{n} term(s) found",
        "label_recorte_principal": "Primary Clinical Cohort Slice",
        "help_recorte_principal": "Switches the entire dashboard across: (1) All Cardiovascular (ICD-10 I00-I99), (2) Ischemic Heart Disease (I20-I25), and (3) Other Heart Diseases and Heart Failure (I30-I52 / I50).",
        "label_checkbox_i50": "Focus only on Heart Failure (ICD-10 I50)",
        "help_checkbox_i50": "Restricts the I30-I52 slice exclusively to patients with a Heart Failure diagnosis (ICD-10 I50).",
        "titulo_recorte_i50": "Heart Failure (I50)",
        "nav_anterior_prefixo": "Previous: {rotulo}",
        "nav_anterior_btn": "Previous",
        "nav_anterior_help": "Go back to {titulo}",
        "nav_proxima_prefixo": "Next: {rotulo}",
        "nav_proxima_btn": "Next",
        "nav_proxima_help": "Continue to {titulo}",
        "nav_pagina_de": "Page {idx} of {total}: {rotulo}",
        "subtitulo_pagina_atual": "#### Page {idx} of {total}: {titulo}",
        "msg_erro_cubo_nao_encontrado": "Analytical cube not found at {path}. Run python src/dashboard/gerar_cubo.py before starting the dashboard.",
        "msg_nenhum_paciente": "No patients found for the current filter combination.",
        "caption_escopo_documental_fixo": "**Fixed reference scope:** methodological framework and study dictionary.",
        "pecot_prefixo": "Research Question (PECOT):",
        "pecot_codigo_cores": "Color key:",
        "pecot_pergunta_html": (
            'Among <span style="color: {cP}; font-weight: 600;">(P) adults in SUS with cardiometabolic '
            'diseases</span>, how are '
            '<span style="color: {cE}; font-weight: 600;">(E) prior access to the high-cost SUS '
            'pharmacy (CEAF) and outpatient cardiology care</span>, '
            '<span style="color: {cC}; font-weight: 600;">(C) compared with patients without such '
            'follow-up</span>, associated with '
            '<span style="color: {cO}; font-weight: 600;">(O) the risk of entering the Top 5% highest '
            'cardiovascular spenders, total spending, and in-hospital mortality</span> '
            '<span style="color: {cT}; font-weight: 600;">(T) over the following two years '
            '(2024-2025 vs. 2022-2023)</span>?'
        ),
        "compacto_bi": "B",
        "compacto_mi": "M",
        "compacto_mil": "K",
        "nao_disponivel": "N/A",
        "nao_aplicavel": "N/A",
        "sim": "Yes",
        "nao": "No",
        "sufixo_mes": "/month",
        "ligacao_a": " to ",
        "box1_titulo": "What are we investigating?",
        "box1_caption": "Under SUS budget constraints (EC 95 and LC 200), preventing avoidable cardiovascular hospitalizations frees finite resources for timely outpatient care.",
        "box2_titulo": "What did we find?",
        "box2_corpo": "In the active slice, **{reg} exit the Top 5%**, with an effective drop in mean spending from **{gbase} to {gout}/patient** (only {pers} persist). Nearly 60% of future spending in the national cohort ({pct_inc} in the current slice; {n_inc} new entrants) comes from patients who were not in the Top 5%, a group with lower prior CEAF access (OR = {or_ceaf}).",
        "box3_titulo": "What does this mean in practice?",
        "box3_corpo": "Tracking only high-cost survivors reaches less than 5% of future spending. Proactively identifying the **{n_inc} at-risk patients** before ICU admission (signals: UPA >= 3x, prior hospitalization, and no CEAF) and accelerating CEAF linkage potentially avoids severe hospitalizations and deaths (estimated potential savings of {econ} per avoided case).",
        "caption_escopo_dinamico": "**Dynamic scope:** indicators and charts on this page update according to the Clinical Slice and Sidebar Filters.",
        "kpi1_label": "Patients in Slice (2022-2025)",
        "kpi1_delta": "{pct} active in 2024-2025 ({ativos} / {total})",
        "kpi1_help": "Total adults alive as of Dec 31, 2023 matching active filters. The lower line shows follow-up linkage: how many had an outpatient (SIA) or inpatient (SIH) record in 2024-2025.",
        "kpi2_label": "Top 5% Exit vs. New Entrants",
        "kpi2_value": "{pct} exited",
        "kpi2_delta": "Persistence: {pers} ({n_pers}/{n_top5}) | New entrants: {n_inc}",
        "kpi2_help": "Shows Top 5% dynamics (the highest 5% CV spenders). Among those in the Top 5% in 2022-2023, most exited in 2024-2025 (regression to the mean) with a real drop in mean spending (Brazil: from R$ 19,806 to R$ 949/patient, median R$ 10, below the overall mean of R$ 2,001). Also reports new Top 5% entrants in 2024-2025.",
        "kpi3_rotulo_exato": "Exact quantile",
        "kpi3_rotulo_ponderado": "Weighted quantile",
        "kpi3_detalhe_geral": "Median {med} (IQR {iiq}, {rot}) | {sih} SIH",
        "kpi3_detalhe_subgrupo": "Subgroup total CV: {cv} | Slice median {med} ({rot})",
        "kpi3_label": "CV Spending 2024-2025 ({recorte})",
        "kpi3_help": "Total SUS expenditure in 2024-2025 combining hospital admissions (SIH) and high-complexity outpatient care (SIA). The median reflects the typical patient (50% spend less) and IQR shows the spread of the central 50%.",
        "kpi4_label": "In-Hospital CV Mortality (2024-2025)",
        "kpi4_delta": "{obitos} deaths / {total} pat | {aihs} AIHs per 100 pat",
        "kpi4_help": "Share of patients in the slice with an in-hospital death recorded during a cardiovascular admission in SIH/SUS in 2024-2025 (excludes out-of-hospital deaths). AIHs per 100 pat shows hospital admission volume per 100 patients.",
        "caption_resumo_kpis": "Active slice: {recorte} | Baseline Top 5%: {n_top5} patients | New incident Top 5% entrants in 2024-2025: {n_inc} ({pct_inc} of baseline non-Top 5%) | CV ICU bed-days: {uti}",
        "subtitulo_pareto_composicao": "Pareto Concentration and Spending Composition (Hospital vs. Outpatient)",
        "info_pareto_composicao": (
            "**What these two charts show in practice:**\n"
            "- **Extreme concentration:** a **5% minority of patients** concentrates over **60%** of all cardiovascular spending in SUS.\n"
            "- **Hospital-driven bill:** most future spending comes from inpatient hospitalizations (blue SIH bars), not continuous outpatient follow-up (SIA).\n"
            "- **Preventive target:** these cost spikes arise mainly among acute new entrants who can be screened prior to admission."
        ),
        "grafico_pareto_vazio": "Pareto Curve (no data available)",
        "grafico_pareto_titulo": "Pareto Curve: {recorte} ({regiao})",
        "grafico_pareto_hover": "<b>{periodo}</b><br>Top %{{x}}% of patients<br>Account for %{{y:.1f}}% of spending<extra></extra>",
        "grafico_pareto_igualdade": "Theoretical equality",
        "grafico_pareto_anot_top5": "Top 5% = {pct}",
        "grafico_pareto_eixo_x": "Cumulative share of highest-spending patients (%)",
        "grafico_pareto_eixo_y": "Cumulative share of spending (%)",
        "grafico_comp_vazio": "Hospital vs. Outpatient Composition",
        "grafico_comp_titulo": "CV Spending Composition (2024-2025): Hospital vs. Outpatient",
        "grafico_comp_sih_nome": "Hospital (deduplicated SIH/SP)",
        "grafico_comp_sih_txt": "{pct} SIH",
        "grafico_comp_sih_hover": "<b>%{x}</b><br>Hospital Spending (SIH): R$ %{customdata[0]:,.2f}<br>Patients (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_sia_nome": "Outpatient (high-complexity SIA)",
        "grafico_comp_sia_txt": "{pct} SIA",
        "grafico_comp_sia_hover": "<b>%{x}</b><br>Outpatient Spending (SIA): R$ %{customdata[0]:,.2f}<br>Patients (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_eixo_y": "Cardiovascular Spending 2024-2025 (R$ millions)",
        "grafico_comp_eixo_x": "Economic Trajectory (2022-2023 -> 2024-2025)",
        "grafico_traj_gasto_vazio": "Trajectory Dynamics: Mean Spending",
        "grafico_traj_gasto_titulo": "Regression to the Mean and Transition: Mean CV Spending per Patient",
        "grafico_traj_gasto_base": "Baseline (2022-2023)",
        "grafico_traj_gasto_base_hover": "<b>%{x}</b><br>Baseline (2022-2023): R$ %{y:,.2f}/pat<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_seg": "Follow-up (2024-2025)",
        "grafico_traj_gasto_seg_hover": "<b>%{x}</b><br>Follow-up mean (2024-2025): R$ %{y:,.2f}/pat<br>Exact CV median: R$ %{customdata[1]:,.2f}/pat<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_eixo_y": "Mean CV spending per patient (R$)",
        "grafico_traj_gasto_eixo_x": "Longitudinal Trajectory",
        "grafico_traj_mort_vazio": "In-Hospital Mortality by Trajectory",
        "grafico_traj_mort_titulo": "In-Hospital CV Mortality (2024-2025) by Trajectory",
        "grafico_traj_mort_hover": "<b>%{x}</b><br>In-hosp CV mortality: %{y:.2f}%<br>Deaths / Patients: %{customdata[0]:,} / %{customdata[1]:,}<br>Admissions/patient: %{customdata[2]:.2f}<extra></extra>",
        "grafico_traj_mort_eixo_y": "In-Hospital CV Mortality (%)",
        "grafico_traj_mort_eixo_x": "Longitudinal Trajectory",
        "grafico_anual_vazio": "Annual Series (no data)",
        "grafico_anual_titulo": "Annual Series (2022-2025): Pareto Concentration vs. Persistence ({recorte}, {regiao})",
        "grafico_anual_top10": "Top 10% Concentration (%)",
        "grafico_anual_top5": "Top 5% Concentration (%)",
        "grafico_anual_top1": "Top 1% Concentration (%)",
        "grafico_anual_pers": "Next-Year Top 5% Persistence (%)",
        "grafico_anual_pers_hover": "Origin year: %{x}<br>Next-year Top 5% persistence: %{y:.1f}%<extra></extra>",
        "grafico_anual_eixo_y": "Percentage (%)",
        "grafico_anual_eixo_x": "Calendar year (2022 to 2025)",
        "grafico_eq_vazio": "Comparison by Stratum",
        "grafico_eq_ceaf_0": "Without Cardioprotective CEAF",
        "grafico_eq_ceaf_1": "With Cardioprotective CEAF",
        "grafico_eq_upa_0": "Fewer than 3 UPA visits (2022-2023)",
        "grafico_eq_upa_1": "Frequent UPA Use >= 3",
        "grafico_eq_inc": "Incident Top 5% Entry (%)",
        "grafico_eq_inc_hover": "<b>%{x}</b><br>Incident Top 5%: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_mort": "In-Hospital CV Mortality (%)",
        "grafico_eq_mort_hover": "<b>%{x}</b><br>CV Mortality: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_titulo": "Incident Top 5% Risk and Mortality by {eixo}",
        "grafico_eq_eixo_y": "Rate (%)",
        "grafico_uf_vazio": "State Proportionality: Mean Spending per Patient vs. Baseline CEAF Coverage",
        "grafico_uf_titulo": "State Proportionality: Mean Spending per Patient vs. Baseline CEAF Coverage (size = sqrt(N))",
        "grafico_uf_hover": "<b>%{customdata[0]}</b> (%{customdata[1]})<br>Patients: %{customdata[2]} (%{customdata[3]} of cohort)<br>Mean Spending per Patient: %{customdata[4]}<br>Gross Spending (2024-2025): %{customdata[5]}<br>Hospital Share (SIH): %{customdata[6]}<br>Baseline CEAF Coverage: %{customdata[7]}<br>Top 5% Incidence: %{customdata[8]}<br>CV Mortality: %{customdata[9]}<extra></extra>",
        "grafico_uf_media_gasto": "Weighted national mean: {valor}/pat",
        "grafico_uf_media_ceaf": "National CEAF mean: {valor}",
        "grafico_uf_eixo_x": "Baseline Cardioprotective CEAF Coverage (%)",
        "grafico_uf_eixo_y": "Mean Cardiovascular Spending per Patient (R$)",
        "grafico_uf_gasto_bruto": "R$ {valor} M",
        "grafico_sim_cat1": "Gross Savings (Avoided Spending)",
        "grafico_sim_cat2": "Intervention / Navigation Cost",
        "grafico_sim_cat3": "Estimated Net Savings",
        "grafico_sim_hover": "<b>%{x}</b><br>Amount: %{text}<extra></extra>",
        "grafico_sim_titulo": "Estimated Potential Financial Balance (Simulated SUS Scenario)",
        "grafico_sim_eixo_y": "Potential Financial Impact (R$ millions)",
        "grafico_lit_cat1": "Top 5% Persistence (%)",
        "grafico_lit_cat2": "Top 5% Spending Concentration (%)",
        "grafico_lit_intl_nome": "International Literature (Wammes et al., 2018)",
        "grafico_lit_intl_txt1": "36.0% (range 24% to 48% with primary care)",
        "grafico_lit_intl_cd1": "Midpoint of 24% to 48% range in networks with primary care",
        "grafico_lit_intl_cd2": "Reference Top 5% concentration with primary care",
        "grafico_lit_sus_nome": "SUS Nexus CV Cohort (SIA+SIH)",
        "grafico_lit_sus_txt1": "7.2% (without primary care)",
        "grafico_lit_sus_cd1": "Biennial persistence (7.17%) in high complexity (SIA+SIH without primary care)",
        "grafico_lit_sus_cd2": "CV spending concentration (64.58%) in the Top 5%",
        "grafico_lit_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
        "grafico_lit_titulo": "SUS Cohort (Nexus CV) vs. International Benchmark (Wammes et al., 2018)",
        "grafico_lit_eixo_x": "Percentage (%)",
        "grafico_farm_cat1": "Dapagliflozin (I50): Worsening / Top 5%",
        "grafico_farm_cat2": "Clopidogrel (I20-I25): Events / Top 5%",
        "grafico_farm_cat3": "Atorvastatin (I20-I25): Events / Top 5%",
        "grafico_farm_cat4": "Sacubitril/Vals. (I50): CV Death",
        "grafico_farm_cat5": "Sacubitril/Vals. (I50): Hosp. / Top 5%",
        "grafico_farm_trials_nome": "Clinical Trials / Meta-Analyses (HR or RR)",
        "grafico_farm_trials_txt1": "0.70 (with/without T2DM)",
        "grafico_farm_trials_txt3": "0.82 (range 0.78 to 0.85)",
        "grafico_farm_trials_cd1": "DAPA-HF (McMurray et al., NEJM 2019): HF worsening or CV death",
        "grafico_farm_trials_cd2": "CURE Trial (Yusuf et al., NEJM 2001): major CV events",
        "grafico_farm_trials_cd3": "CTT Collaboration (Lancet 2010): lower risk per mmol/L LDL-C",
        "grafico_farm_trials_cd4": "PARADIGM-HF (McMurray et al., NEJM 2014): cardiovascular death",
        "grafico_farm_trials_cd5": "PARADIGM-HF (McMurray et al., NEJM 2014): HF hospitalization",
        "grafico_farm_sus_nome": "SUS Nexus Cohort (OR Overlap Weights ATO)",
        "grafico_farm_sus_txt1": "1.33 (inconclusive; CI 0.80 to 2.19)",
        "grafico_farm_sus_txt2": "0.23 (CI 0.20 to 0.26)",
        "grafico_farm_sus_txt3": "0.88 (CI 0.79 to 0.98)",
        "grafico_farm_sus_txt4": "0.83 (CI 0.72 to 0.95)",
        "grafico_farm_sus_txt5": "0.80 (CI 0.71 to 0.89)",
        "grafico_farm_sus_cd1": "I50 + T2DM subgroup in 2022-23 (95% CI: 0.80 to 2.19; p = 0.27, inconclusive; 131 events; 0/49,193 without T2DM under 22-23 PCDT)",
        "grafico_farm_sus_cd2": "I20-I25 subgroup (Odds Ratio OR = 0.2259 for Top 5%; combined drug + follow-up association)",
        "grafico_farm_sus_cd3": "I20-I25 subgroup (OR = 0.8792 for Top 5%; OR CV death = 0.8517)",
        "grafico_farm_sus_cd4": "I50 subgroup (OR = 0.8256 for in-hospital cardiovascular death)",
        "grafico_farm_sus_cd5": "I50 subgroup (OR = 0.7968 for Top 5% entry or persistence)",
        "grafico_farm_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.3f}<br>%{customdata}<extra></extra>",
        "grafico_farm_titulo": "Real-World SUS Pharmacoeconomics vs. Pivotal Clinical Trials",
        "grafico_farm_nulidade": "Null (1.0)",
        "grafico_farm_eixo_x": "Risk / Odds Ratio (HR, RR, or OR)",
        "p2_caption_escopo": "**Dynamic scope:** updates with the Clinical Slice and Sidebar Filters.",
        "p2_subtitulo_dinamica": "4-Trajectory Dynamics: Mean Spending and In-Hospital Mortality",
        "p2_info_trajetorias": (
            "**Top 5% exit vs. new entrants:**\n"
            "- **High turnover:** in the active slice, **{reg}** of baseline Top 5% patients exited the high-cost group (persistence of only **{pers}**).\n"
            "- **Genuine spending drop:** those who exited reduced mean spending from **{gbase}** to **{gout}/patient** (median **{med}**, below the overall mean of {gmedia}).\n"
            "- **Driver of future spending:** new entrants concentrate **{pct_inc}** of next-period spending and high in-hospital mortality."
        ),
        "tab_traj_col_traj": "Trajectory",
        "tab_traj_col_pac": "Patients (N)",
        "tab_traj_col_pct_coorte": "% Cohort",
        "tab_traj_col_gasto_base": "Mean Baseline CV",
        "tab_traj_col_gasto_out": "Mean 24-25 CV",
        "tab_traj_col_mediana": "Median 24-25 CV",
        "tab_traj_col_pct_gasto": "% of 24-25 Spending",
        "tab_traj_col_obitos": "CV Deaths (n)",
        "tab_traj_col_mort": "CV Mortality",
        "tab_traj_col_aihs": "Admissions / Pat",
        "p2_subtitulo_anual": "Annual Trend (2022-2025) and Comparison by Profile / CEAF Access",
        "p2_caption_serie_uf": "Annual series scope note: with demographic or state filters active, the annual curve below reflects the General / Macroregion aggregate ({regiao}).",
        "p2_label_eixo": "Comparison axis (incident risk and mortality)",
        "p2_help_eixo": "Choose which demographic or care-access dimension to compare on Top 5% entry and in-hospital CV mortality.",
        "p2_info_anual": (
            "**Practical takeaway from annual trends and risk profiles:**\n"
            "- **Persistent concentration:** every year, the Top 5% concentrates over **60%** of spending, yet few patients remain at the top from one year to the next.\n"
            "- **Pre-admission warning signals:** patients without prior CEAF access or with frequent urgent care visits (**UPA >= 3**) face higher incident Top 5% risk and higher hospital mortality."
        ),
        "p3_caption_escopo": "**Dynamic scope:** follows the Clinical Slice and Sidebar Filters.",
        "p3_subtitulo": "State Proportionality (UF): Mean Spending per Patient vs. Preventive Coverage (CEAF)",
        "p3_info": (
            "**State highlights (Gross spending vs. proportionality):**\n"
            "- **Volume vs. per-patient spending:** São Paulo leads gross CV spending (**R$ 310.1 million**, 40.2% of the cohort) yet ranks **19th** per patient (**R$ 1,675**), supported by the highest baseline CEAF coverage (**29.6%**).\n"
            "- **Preventive gap and hospital reliance:** states with low CEAF coverage show higher proportional spending and SIH reliance, such as **SC (R$ 3,183/pat; 5.7% CEAF)** and **RN (R$ 3,259/pat; 8.1% CEAF)** vs. **CE (R$ 1,078/pat; 25.4% CEAF)**.\n"
            "- **Cross-state correlation (27 states):** higher CEAF coverage correlated with lower CV mortality (**Spearman rho = -0.3938, p = 0.0421**).\n"
            "- **National robustness (460,627 adults):** individual CEAF protection remained consistent after adjusting for 27-state fixed effects (**OR = 0.5546; p < 0.0001**), accounting for state-level SIA/SIH billing variation."
        ),
        "p4_caption_escopo": "**Dynamic scope:** uses real aggregated data matching the selected Clinical Slice and Sidebar Filters.",
        "p4_subtitulo": "Interactive SUS Budget Impact Simulator (Scenarios)",
        "p4_caption_como_usar": "How to use the 4 controls: (1) select the target group, (2) adjust the hypothetical reduction in new Top 5% entrants, (3) set monthly active navigation cost per patient, and (4) choose program duration in months. To test the highest clinical-financial return scenario, select Ischemic Heart Disease (I20-I25) at the top and keep High risk: Frequent UPA (>= 3) without CEAF.",
        "p4_label_estrategia": "Program targeting strategy",
        "p4_help_estrategia": "Defines which baseline non-Top 5% subgroup receives proactive outpatient navigation in this simulated scenario.",
        "p4_label_reducao": "Top 5% entry reduction (%)",
        "p4_help_reducao": "Hypothetical percentage of new extreme-cost entrants into the Top 5% avoided under the preventive strategy.",
        "p4_label_custo": "Navigation cost (R$/pat/month)",
        "p4_help_custo": "Estimated monthly cost per navigated patient (outreach, visits, and CEAF linkage).",
        "p4_label_meses": "Follow-up duration (months)",
        "p4_help_meses": "Duration of the simulated preventive program (in months), used to compute total program cost.",
        "p4_kpi1_titulo": "Target Population Enrolled",
        "p4_kpi1_delta": "{n} expected entrants without intervention",
        "p4_kpi1_help": "Total eligible patients matching the selected targeting rule and expected incident Top 5% cases without intervention.",
        "p4_kpi2_titulo": "Avoided Top 5% Entrants",
        "p4_kpi2_delta": "{n} avoidable hospital admissions",
        "p4_kpi2_help": "Estimated number of patients prevented from entering the Top 5% and corresponding avoidable hospital admissions (SIH).",
        "p4_kpi3_titulo": "Gross Savings vs. Cost",
        "p4_kpi3_delta": "Program cost: {custo} (ROI {roi}x)",
        "p4_kpi3_help": "Estimated potential savings from avoided spending before subtracting program costs, compared against simulated investment and ROI.",
        "p4_kpi4_titulo": "Estimated Net Savings",
        "p4_kpi4_delta": "Break-even: {eq}/pat/month",
        "p4_kpi4_help": "Difference between estimated gross savings and total simulated program cost. Break-even is the maximum monthly cost per patient for the program to pay for itself.",
        "p4_info_economia": (
            "**How to read Estimated Net Savings (simulated scenario):**\n"
            "- **Gain per avoided case:** each avoided Top 5% entry generates estimated potential savings of **{inc}** over two years.\n"
            "- **Program cost across all enrollees:** navigation expenses apply to all **{alvo} monitored patients**.\n"
            "- **Break-even rule:** whenever simulated monthly cost (**{custo_mes}/pat/month**) exceeds break-even (**{eq}/pat/month**), net savings turn negative, showing why risk targeting is essential."
        ),
        "p4_expander_s6": "Official Reference S6: National Scenarios (BIA and BPS Sensitivity)",
        "p4_caption_escopo_s6": "**Fixed national scope** (full cohort of 460,627 adults; unchanged by sidebar filters).",
        "p4_caption_base_s6": "National baseline (21,380 incident entrants): mean spending of {g_inc} vs. {g_est} in the stable group (estimated potential savings of {econ} per avoided case in simulated scenarios).",
        "p4_subtitulo_bia": "**Official Simulated Scenarios (BIA: Incident Entry Reduction)**",
        "p4_subtitulo_bps": "**External BPS / CONITEC Sensitivity (Dapagliflozin vl_apres = 0)**",
        "p5_info_escopo": "**Fixed national scope:** these adjusted statistical models and literature comparisons were estimated on the full national cohort (n = 460,627) and do not change with sidebar filters.",
        "p5_subheader": "Adjusted Statistical Evidence and Scientific Literature",
        "p5_info_aguardando": "Waiting for dados/deploy/resultados_estatisticos.json from the analytics module (src/analytics/). Once available, this section automatically displays specification tests (Modified Park, Pregibon, AUC-ROC, Brier) and estimates from the Multinomial Logit, Two-Part Model, and I20-I25 / I50 subgroup analyses.",
        "p5_info_sem_chaves": "resultados_estatisticos.json loaded without expected specification or model keys. Verify the schema in dados/deploy/resultados_estatisticos.json.",
        "p5_subtitulo_lit": "### Comparison of Main Findings with Scientific Literature",
        "p5_caption_lit": "Structured synthesis across international and Brazilian benchmarks (Top 5% concentration, regression to the mean, incident entry prediction and calibration, pivotal clinical trials, clinical follow-up, and fiscal constraint) versus SUS Nexus findings.",
        "p5_info_lit_1": (
            "**How to read (Concentration and Persistence):**\n"
            "- **Higher top concentration:** in SUS high complexity (SIA+SIH without Primary Care), the Top 5% accounts for **64.6%** of spending (vs. ~55% in Wammes et al., 2018).\n"
            "- **Lower two-year persistence:** only **7.2%** stay in the Top 5% (vs. 24% to 48% in literature) because acute inpatient spikes regress to the mean."
        ),
        "p5_info_lit_2": (
            "**How to read (Pharmacoeconomics vs. Pivotal Trials):**\n"
            "- **Visual rule:** values **below 1.0** (left of the dashed line) indicate lower observed risk; when the 95% CI crosses **1.0**, the estimate is **inconclusive**.\n"
            "- **Clinical convergence:** **Sacubitril/Valsartan (I50)** and **Atorvastatin (I20-I25)** closely match PARADIGM-HF and CTT.\n"
            "- **Combined care signal:** **Clopidogrel (I20-I25)** captures both drug protection and continuous outpatient linkage (vs. CURE).\n"
            "- **Why Dapagliflozin (1.33; CI 0.80 to 2.19; p = 0.27) is inconclusive:** unlike overall CEAF (**OR = 0.51**), 2022-2023 guidelines restricted use to diabetic patients (0/49,193 without T2DM), leaving a small HF+T2DM sample (4,223 patients; 131 events) followed by expansion to 118.5k users in 2024-2025 in the control arm."
        ),
        "p5_exp_spec": "Technical Details: Specification and Validation ({n})",
        "p5_cap_spec": "Formal empirical specification tests: Modified Park, Pregibon, 70/30 holdout (AUC-ROC = discrimination; Brier = probability calibration), and covariate SMD balance (IPTW/ATO).",
        "p5_exp_m1_m2": "Technical Details: Logit and Two-Part Model ({n})",
        "p5_cap_m1_m2": "Average marginal effects (AME in percentage points), adjusted odds ratios (OR < 1 indicates lower observed risk), and adjusted spending differences via Two-Part G-computation.",
        "p5_exp_m3": "Technical Details: Subgroups I20-I25 and I50 ({n})",
        "p5_cap_m3": "Indication-stratified observational pharmacoeconomics (I20-I25 and I50) comparing multivariable models, IPTW, and Overlap Weights (ATO) to balance baseline severity.",
        "p5_exp_sens": "Technical Details: Sensitivity Analyses S1-S6 ({n})",
        "p5_cap_sens": "Mandatory sensitivity checks S1-S6: cost per alive month, survivors, 24-25 linked subset, 14 groups + dialysis, BMI (MNAR), BIA, and BPS.",
        "res_ceaf_nacional": "in the national cohort, only {pct} of entrants had prior cardioprotective CEAF (high-cost SUS pharmacy) dispensing at baseline",
        "res_ceaf_recorte": "only {pct} had prior cardioprotective CEAF (high-cost SUS pharmacy) dispensing at baseline",
        "res_c1_titulo": "1. Top 5% Exit, Real Spending Drop, and New Entrants",
        "res_c1_destaque": "{reg} exit Top 5% | Mean falls from {gbase} to {gout}/pat",
        "res_c1_corpo": "Only {pers} persist in the Top 5% across biennia. Those who exit show an effective drop in mean spending from {gbase} to {gout}/patient (median {med}, below the overall mean of {gmedia}), confirming real return to low cost. Meanwhile, the {n_inc} new entrants drive {pct_inc} of 2024-2025 CV spending ({soma_inc}), and {ceaf_obs}.",
        "res_c1_rodape": "Looking only at past high spenders misses the vast majority of upcoming severe cases.",
        "res_txt_clop": "Clopidogrel in I20-I25 was associated with lower odds of Top 5% entry (OR = {or_top5}), lower CV death (OR = {or_obt}), and lower spending ({gasto})",
        "res_txt_sacub": "Sacubitril/Valsartan in I50 was associated with lower odds of Top 5% entry (OR = {or_top5}) and lower CV death (OR = {or_obt})",
        "res_c2_destaque_ic": "Sacubitril (I50): OR {or_sacub} | Clopidogrel (I20-I25): OR {or_clop}",
        "res_c2_corpo_ic": "Focusing on {sub} (balanced groups under ATO weighting), {sacub}. In parallel, {clop}.",
        "res_c2_destaque_geral": "Clopidogrel (I20-I25): OR {or_clop} | Sacubitril (I50): OR {or_sacub}",
        "res_c2_corpo_geral": "In clinically comparable subgroups (ATO weighting): {clop}. Additionally, {sacub}.",
        "res_c2_titulo": "2. Real-World Clinical-Economic Associations",
        "res_c2_rodape": "Cardioprotective CEAF therapy was associated with lower risk of critical outcomes and lower hospital pressure.",
        "res_c3_titulo": "3. Practical Translation for SUS",
        "res_c3_destaque": "Screen risk before the 1st high-cost admission",
        "res_c3_corpo": "Instead of following only past high spenders, care teams can prioritize the {n_inc} patients at highest risk of a new cost spike ({taxa} of non-Top 5% in slice) using prior signals: UPA >= 3x, prior SIH hospitalization, HF/ischemia/CKD, and no CEAF access (estimated potential savings of {econ} per avoided case in simulated scenarios).",
        "res_c3_rodape": "Timely outpatient navigation can help prevent high-complexity readmissions.",
        "econ_c1_titulo": "1. CEAF Access & Homogeneous Subgroups",
        "econ_c1_destaque": "Overlap Weights (ATO): max SMD = {smd}",
        "econ_c1_corpo": "Exact balance across clinical profiles (baseline SMD up to {smd_antes} reduced to {smd}; 100% < 0.10). Clopidogrel in I20-I25 was associated with lower risk (OR = {or_clop_top5} for Top 5%, OR = {or_clop_obt} for CV death) and lower spending ({gasto_clop}). Sacubitril/Valsartan in I50 showed OR = {or_sacub_top5} (Top 5%) and OR = {or_sacub_obt} (CV death).",
        "econ_c1_rodape": "Comparison within clinical indication attenuates severity confounding.",
        "econ_c2_titulo": "2. Empirically Validated Econometric Rigor",
        "econ_c2_destaque": "Park lambda = {lam} ({fam}) | AUC-ROC = {auc}",
        "econ_c2_corpo": "Two-Part GLM validated by Modified Park Test (lambda = {lam}, {fam_full}, state-clustered SE) and Pregibon Link Test (eta^2 = {eta2}, p {p_preg}). On out-of-sample risk prediction (70/30 holdout), AUC-ROC = {auc} and Brier = {brier}: observed risk grows {razao}x from the 1st decile ({d1}) to the 10th decile ({d10}, vs. {pred10} predicted).",
        "econ_c2_rodape": "Zero temporal leakage: 2022-2023 predictors and 2024-2025 outcomes.",
        "econ_c3_titulo": "3. Consistency Across 6 Sensitivities (S1-S6)",
        "econ_c3_destaque": "Linked 24-25: {pct_rast} (n = {n_s3})",
        "econ_c3_corpo": "Findings hold after censoring for death (S1 cost/alive month; S2 survivors n = {n_s2}, regression {reg_s2}), linked 24-25 subset (S3: {pct_rast}, persistence {pers_s3}), 14 groups + dialysis (S4), unimputed BMI (S5 MNAR), and BIA/BPS (S6).",
        "econ_c3_rodape": "Explore all 25 checks and 127 estimates in the technical expanders below.",
        "bia_col_red": "Incident Top 5% Reduction",
        "bia_col_evit": "Avoided Entrants (N)",
        "bia_col_bruta": "Gross Savings (R$)",
        "bia_col_liq": "Net Savings vs. Stable (R$)",
        "bia_col_pct": "% of 24-25 CV Spending",
        "bps_col_cen": "Price Scenario (Dapagliflozin 1A)",
        "bps_col_mensal": "Monthly Cost (R$)",
        "bps_col_imp_base": "Imputed Base 22-23 (R$)",
        "bps_col_imp_seg": "Imputed Seg. 24-25 (R$)",
        "bps_col_imp_ic": "Imputed HF I50 24-25 (R$)",
        "bps_col_acres": "Uplift over Native CV",
        "bps_col_ref": "External Reference",
        "spec_col_mod": "Model / Stage",
        "spec_col_teste": "Test / Metric",
        "spec_col_est": "Statistic",
        "spec_col_p": "p-value",
        "spec_col_interp": "Interpretation",
        "mod_col_sub": "Model / Subgroup",
        "mod_col_var": "Variable / Contrast",
        "mod_col_est": "Estimate",
        "mod_col_ic": "95% CI",
        "mod_col_p": "p-value",
        "mod_col_obs": "Notes",
        "prefix_m1": "Model 1",
        "prefix_m2": "Model 2",
        "prefix_subgrupo": "Subgroup ",
        "prefix_sensibilidade": "Sensitivity ",
        "spec_p1_metrica": "Part 1 Logit (Prob. Cost > 0)",
        "spec_p1_est": "AUC-ROC {auc} | Brier {brier} | Pseudo-R2 {r2}",
        "spec_p1_interp": "N = {n} ({ev} with spending > 0)",
        "spec_park_metrica": "Modified Park Test",
        "spec_park_est": "lambda = {lam} (SE {se}; 95% CI: {ic})",
        "spec_park_interp": "Selected family: {fam} (state-clustered)",
        "spec_preg_metrica": "Pregibon Link Test (Log Link)",
        "spec_preg_est": "eta^2 = {eta} (z = {z})",
        "spec_preg_interp": "Log link specification check on Part 2 GLM",
        "spec_m1a_mod": "Model 1a: Multinomial Logit (4 Trajectories)",
        "spec_m1a_met": "Global Fit and Convergence",
        "spec_m1a_est": "Pseudo-R2 {r2} | AIC {aic}",
        "spec_m1a_interp": "N = {n}, {cl} state clusters, converged = {conv}",
        "mod_m1a_sub": "Model 1a: Multinomial Logit (AME)",
        "mod_m1a_cls_inc": "New Incident Top 5%",
        "mod_m1a_cls_pers": "Persistent Top 5%",
        "mod_m1a_obs": "State-cluster SE = {se} pp",
        "spec_m1b_holdout_mod": "Model 1b: Top 5% Entry Logit (70/30 Holdout)",
        "spec_m1b_holdout_met": "AUC-ROC and Brier Score (Test)",
        "spec_m1b_holdout_est": "AUC-ROC {auc} | Brier Score {brier}",
        "spec_m1b_holdout_interp": "Test N = {n} ({ev} incident); Train AUC {auc_tr}",
        "spec_m1b_sob_mod": "Model 1b: Top 5% Entry Logit (At Risk)",
        "spec_m1b_sob_met": "In-Sample Discrimination and EPV",
        "spec_m1b_sob_est": "AUC-ROC {auc} | Brier {brier} | EPV {epv}",
        "spec_m1b_sob_interp": "N = {n} baseline non-Top 5% ({ev} events)",
        "mod_m1b_sub": "Model 1b: Binary Logit Top 5% Entry",
        "mod_m1b_obs_or": "Adjusted OR (state-clustered)",
        "spec_m2_mod": "Model 2: Two-Part CV Spending",
        "spec_m2_p2_met": "Part 2 GLM Log",
        "spec_m2_p2_est": "Deviance {dev} | AIC {aic}",
        "spec_m2_p2_interp": "{fam} on N = {n} positives (Krinsky-Robb 200 sims)",
        "mod_m2_sub": "Model 2: Two-Part G-computation (R$)",
        "mod_m2_obs": "Exposed {exp} vs. Unexposed {nexp}",
        "sg_i20_i25": "Subgroup I20-I25 (Ischemic Heart Disease)",
        "sg_i50": "Subgroup I50 (Heart Failure)",
        "drug_clopid": "Clopidogrel (CEAF)",
        "drug_atorva": "Atorvastatin (CEAF)",
        "drug_sacub": "Sacubitril/Valsartan (CEAF)",
        "drug_dapa": "Dapagliflozin (HF+T2DM)",
        "spec_m3_mod": "Model 3: {sg}",
        "spec_m3_met": "Multivariable Logits (Top 5% and CV Death)",
        "spec_m3_est": "AUC Top5% {auc_ent} | AUC Death {auc_obt}",
        "spec_m3_interp": "Total N = {n}; CV Deaths = {obt} ({taxa})",
        "spec_m3_ps_mod": "Model 3: {sg} - {drug}",
        "spec_m3_ps_met": "Propensity Score and Balance (IPTW / ATO)",
        "spec_m3_ps_est": "PS AUC {auc} | Max SMD pre {antes} -> IPTW {iptw} / ATO {ato}",
        "spec_m3_ps_suporte": " | Common support HF+T2DM (base_dm=1)",
        "spec_m3_ps_interp": "N = {n} ({trat} treated); ATO {pct} SMD < 0.10{nota}",
        "mod_m3_ent_mv": "{drug} | Top 5% Entry (Multivariable)",
        "mod_m3_ent_mv_obs": "N at risk = {n}",
        "mod_m3_obt_mv": "{drug} | In-Hosp CV Death (Multivariable)",
        "mod_m3_tp_mv": "{drug} | Two-Part CV Spending (Multivariable)",
        "mod_m3_obs_suporte": "Common support HF+T2DM (n=4,223)",
        "mod_m3_ent_met": "{drug} | Top 5% Entry ({met})",
        "mod_m3_obt_met": "{drug} | In-Hosp CV Death ({met})",
        "mod_m3_tp_met": "{drug} | Two-Part CV Spending ({met})",
        "sens_s1_lbl": "S1: Cost per Alive Month (2024-2025)",
        "sens_s2_lbl": "S2: Survivors Subsample (n=443,135)",
        "sens_s3_lbl": "S3: Linked 24-25 Subsample (n=443,302)",
        "sens_s4a_lbl": "S4a: All 14 Cardiometabolic Groups",
        "sens_s4b_lbl": "S4b: CV Spending + Dialysis (sia_at)",
        "spec_sens_met": "Modified Park and Part 1 AUC",
        "spec_sens_est": "lambda = {lam} | AUC {auc}",
        "mod_sens_sub": "Sensitivity {lbl}",
        "mod_sens_s2_sub": "Sensitivity S2: Survivors Subsample",
        "mod_sens_s2_var": "Top 5% Persistence Rate excluding deaths",
        "mod_sens_s2_obs": "Regression to the mean: {reg} (n={n})",
        "mod_sens_s3_sub": "Sensitivity S3: Linked Subsample",
        "mod_sens_s3_var": "Top 5% Persistence Rate (active 24-25)",
        "spec_s5_mod": "S5: BMI Subcohort (sia_am MNAR)",
        "spec_s5_met": "Modified Park and AUC-ROC",
        "spec_s5_est": "lambda = {lam} | AUC Top5% {auc_ent} | AUC Death {auc_obt}",
        "spec_s5_interp": "{fam} | n = {n} (unimputed)",
        "mod_sens_s5_sub": "Sensitivity S5: BMI Subcohort (MNAR sia_am)",
        "mod_sens_s5_obs": "n = {n} sia_am users",
        "mod_sens_s6_bia_sub": "Sensitivity S6: Budget Impact Analysis (BIA)",
        "mod_sens_s6_bia_var": "{red} reduction in incident Top 5% entrants",
        "mod_sens_s6_bia_ic": "Gross: {bruta}",
        "mod_sens_s6_bia_obs": "{evit} avoided ({pct} of CV spending)",
        "mod_sens_s6_bps_sub": "Sensitivity S6: BPS Valuation Dapagliflozin (1A)",
        "mod_sens_s6_bps_var": "{cen} ({mensal}/month)",
        "mod_sens_s6_bps_ic": "HF I50: {ic_val}",
        "mod_sens_s6_bps_obs": "{acr} over native CV ({ref})",
        "p6_caption_escopo": "**Methodological reference and study dictionary (fixed documentation scope).**",
        "ctx_expander_titulo": "Fiscal Context, Initial Hypotheses (H1 & H2), and Research Question (PECOT)",
        "ctx_subtitulo": "Fiscal Context, Initial Hypotheses (H1 & H2), and Research Question (PECOT)",
        "ctx_restricao_titulo": "**SUS Fiscal Constraint and Origin of the Question**",
        "ctx_restricao_b1": "- **Budget constraint:** Under Brazil's Spending Cap (EC 95/2016) and New Fiscal Framework (LC 200/2023), slower real growth in primary health spending makes preventing avoidable cardiovascular hospitalizations essential to free finite budget for timely outpatient care (fiscal opportunity cost).",
        "ctx_restricao_b2": "- **Core question:** Does focusing the budget exclusively on today's Top 5% spenders (static snapshot) solve future costs, or does next period's spending arise largely from new acute cases lacking outpatient protection today?",
        "ctx_hipoteses_titulo": "**Initial Hypotheses (H1 & H2)**",
        "ctx_h1": "- **H1 (Regression to the mean):** Most current Top 5% spenders are transient; the largest share of future spending arises from new incident entrants coming from the lower-cost 95%.",
        "ctx_h2": "- **H2 (CEAF access signal):** Prior dispensing of cardioprotective CEAF medications (high-cost SUS pharmacy) is associated with lower risk of extreme admissions (SIH) and lower in-hospital death within ischemic (`I20-I25`) and heart failure (`I50`) subgroups.",
        "ctx_pecot_titulo": "**Research Question (PECOT)**",
        "conc_subtitulo": "Conclusion and Benefits of the Nexus Methodology",
        "conc_sintese_titulo": "**Synthesis of Clinical and Economic Findings**",
        "conc_sintese_md": "- Most patients in the Top 5% of cardiovascular spending in `2022-2023` exit that tier in the following two years, while the largest share of future spending comes from acute new entrants.\n- Prior outpatient cardiology follow-up and cardioprotective CEAF dispensing are associated with lower risk of extreme hospitalizations and lower in-hospital mortality within ischemic (`I20-I25`) and heart failure (`I50`) strata.",
        "conc_beneficios_titulo": "**Benefits of the Nexus Methodology for This Study**",
        "conc_beneficios_md": "- **Privacy-preserving longitudinal linkage (LGPD):** without individual identification, deterministic linkage connected inpatient admissions (SIH) with high-cost outpatient pharmacy and specialty care (SIA) for the same adult across 4 years (`2022 to 2025`).\n- **Trajectory insight impossible in isolated tables:** this linkage separated persistent high spenders from acute new Top 5% entrants and tied prior outpatient therapy to future hospital outcomes, overcoming limits of disconnected annual SUS tables.",
        "met_expander_titulo": "General Methodology and Nexus Database",
        "met_p1_titulo": "**1) Database and Benefits of the Nexus Methodology**",
        "met_p1_md": "- **Source and Mandatory Citation:** {citacao}.\n- **Longitudinal Linkage:** the Nexus Cardiometabólico framework deterministically links inpatient admissions (**SIH**) with high-cost medicines and outpatient care (**SIA**) for the same adult across 4 years (`2022 to 2025`) with full LGPD privacy, building a cohort of **460,627 adults** (aged 18+) active in `2022-2023` and alive on `2023-12-31`.\n- **Decisive Analytical Benefit:** tracking each patient across outpatient clinic, specialty pharmacy, and hospital over 4 years distinguishes persistent high spenders from acute new Top 5% entrants and links prior ambulatory therapy to future hospital outcomes.",
        "met_p2_titulo": "**2) Data Hygiene and Temporal Separation**",
        "met_p2_md": "- **Hospital Deduplication (`sih_sp`):** each admission is collapsed by unique episode (`atendimento_id`), avoiding counting hospital line-items inflated by **21.7x** per AIH.\n- **Strict Temporal Separation (`dt_atend`):** all clinical, care-use, and medication covariates are measured strictly in the baseline window (`2022-2023`), separated from prospective outcomes (`2024-2025`).\n- **Immortal Time Bias Control:** exclusion of **6,348 baseline in-hospital deaths** occurring on or before `2023-12-31`.\n- **Programmatic Anti-Leakage and LGPD Guard:** automated suite of **67 `assert` checks** guaranteeing zero future leakage and zero individual re-identification, powering the dashboard exclusively via the **1.69 MB** anonymous cube in `dados/deploy/`.",
        "met_p3_titulo": "**3) Statistical Strategy (3 Pillars)**",
        "met_p3_md": "- **Pillar 1 (Trajectory & Risk Logistic Regression):** Multinomial Logit comparing the four spending trajectories and Binary Logit with `70/30` out-of-sample validation (`AUC-ROC`, Brier Score, and decile calibration).\n- **Pillar 2 (Two-Part Expenditure Model):** combines Logit (probability of positive cost) and Gamma/Log GLM (cost intensity among positive spenders), addressing excess zeros and right skewness.\n- **Pillar 3 (Clinical Stratification & Overlap Weights):** indication-stratified analysis within Ischemic Heart Disease (`I20-I25`) and Heart Failure (`I50`), using Overlap Weights (ATO) to balance observed baseline severity. All estimates represent **observational associations**, not experimental proof.",
        "lim_expander_titulo": "Structural Data Limitations (SIH/SIA and Nexus)",
        "lim_intro": "Interpretation of results must account for the following structural boundaries of SUS administrative systems (`SIH` and `SIA`) and the Nexus dataset construction:",
        "lim_info_uf": (
            "**Note on state heterogeneity (27 states):**\n"
            "- **Unequal sample sizes:** less populous states have fewer observed patients and higher statistical variance.\n"
            "- **SIA/SIH billing practices:** operational coding differs across states between outpatient authorizations (`SIA/APAC`) and hospital admissions (`SIH`), requiring caution when comparing crude rates."
        ),
        "dl_subtitulo": "Official Documents for Download (PDF)",
        "dl_artigo_titulo": "Full Scientific Manuscript (Deliverable A)",
        "dl_artigo_desc": "Complete RECORD/STROBE and ISPOR-compliant manuscript (16 pages), detailing econometric specifications, sensitivities S1-S6, and verified references.",
        "dl_artigo_btn": "Download Scientific Paper (PDF)",
        "dl_artigo_indisp": "Paper PDF file not found in docs/.",
        "dl_poster_titulo": "Scientific Poster A0 (Deliverable A)",
        "dl_poster_desc": "High-resolution portrait A0 vector poster (841 x 1,189 mm) with color-coded PECOT question, 4 KPIs, 3 charts, and dashboard QR Code.",
        "dl_poster_btn": "Download A0 Scientific Poster (PDF)",
        "dl_poster_indisp": "Poster PDF file not found in reports/poster/.",
        "glos_expander_titulo": "Searchable Glossary of Terms, Acronyms, and Variables",
        "glos_label_busca": "Search glossary",
        "glos_placeholder_busca": "Type an acronym, indicator, or variable...",
        "glos_caption_count": "{n} glossary term(s) matched (out of {total} entries).",
        "glos_col_cat": "Category",
        "glos_col_termo": "Term / Acronym",
        "glos_col_exp": "Explanation",
        "glos_cat_dim": "Cube Dimension",
        "glos_cat_met": "Cube Metric",
    },
    "es": {
        "page_title": "Study-a-thon 2026 | El Punto Ciego del Presupuesto Cardíaco en el SUS",
        "titulo_principal": "El Punto Ciego del Presupuesto Cardíaco en el SUS: ¿Estamos Siguiendo a los Pacientes Correctos?",
        "label_idioma": "Idioma / Language",
        "help_idioma": "Cambia el idioma de todo el tablero entre Português, English y Español.",
        "toggle_tema_escuro": "Tema oscuro",
        "help_tema_escuro": "Alterna instantáneamente la apariencia del tablero entre modo oscuro y modo claro.",
        "header_filtros": "Filtros Demográficos y Regionales",
        "btn_limpar_filtros": "Limpiar filtros (Brasil)",
        "help_limpar_filtros": "Elimina todas las selecciones demográficas y regionales para volver al total nacional.",
        "label_filtro_regiao": "Macrorregión de Residencia",
        "help_filtro_regiao": "Filtra los pacientes por la macrorregión del municipio de residencia. Déjelo vacío para incluir todo Brasil.",
        "label_filtro_uf": "Estado de Residencia (UF)",
        "help_filtro_uf": "Filtra por estado (UF) de residencia del paciente. Cuando se selecciona una macrorregión arriba, lista solo sus estados.",
        "label_filtro_faixa": "Grupo Etario",
        "help_filtro_faixa": "Filtra por grupo de edad del paciente (adultos de 18 años o más) en el primer registro cardiometabólico observado.",
        "label_filtro_sexo": "Sexo",
        "help_filtro_sexo": "Filtra por sexo registrado en el sistema de salud (Femenino o Masculino).",
        "label_filtro_raca": "Raza/Color",
        "help_filtro_raca": "Filtra por raza/color registrada en las atenciones del SUS, permitiendo evaluar desigualdades regionales y clínicas.",
        "caption_sidebar_dados": "Lectura exclusiva de dados/deploy/ vía DuckDB y Parquet (< 1s). Los filtros vacíos representan todo Brasil.",
        "popover_glossario": "Glosario buscable",
        "help_popover_glossario": "Abra esta ventana emergente para buscar siglas, términos estadísticos y variables sin salir de la vista actual.",
        "label_busca_glossario_popup": "Buscar término o sigla",
        "placeholder_busca_glossario_popup": "Ej.: CEAF, OR, SIH, calibración...",
        "caption_termos_encontrados": "{n} término(s) encontrado(s)",
        "label_recorte_principal": "Recorte Clínico Principal",
        "help_recorte_principal": "Alterna todo el tablero entre: (1) Cardiovascular General (CIE I00-I99), (2) Enfermedad Isquémica del Corazón (I20-I25) y (3) Otras Enfermedades del Corazón e Insuficiencia Cardíaca (I30-I52 / I50).",
        "label_checkbox_i50": "Enfocar solo Insuficiencia Cardíaca (CIE-10 I50)",
        "help_checkbox_i50": "Restringe el recorte I30-I52 exclusivamente a pacientes con diagnóstico de Insuficiencia Cardíaca (CIE-10 I50).",
        "titulo_recorte_i50": "Insuficiencia Cardíaca (I50)",
        "nav_anterior_prefixo": "Anterior: {rotulo}",
        "nav_anterior_btn": "Anterior",
        "nav_anterior_help": "Volver a {titulo}",
        "nav_proxima_prefixo": "Siguiente: {rotulo}",
        "nav_proxima_btn": "Siguiente",
        "nav_proxima_help": "Avanzar a {titulo}",
        "nav_pagina_de": "Página {idx} de {total}: {rotulo}",
        "subtitulo_pagina_atual": "#### Página {idx} de {total}: {titulo}",
        "msg_erro_cubo_nao_encontrado": "Cubo analítico no encontrado en {path}. Ejecute python src/dashboard/gerar_cubo.py antes de iniciar el tablero.",
        "msg_nenhum_paciente": "No se encontraron pacientes para la combinación de filtros actual.",
        "caption_escopo_documental_fixo": "**Alcance documental fijo:** referencia metodológica y diccionario del estudio.",
        "pecot_prefixo": "Pregunta de Investigación (PECOT):",
        "pecot_codigo_cores": "Código de colores:",
        "pecot_pergunta_html": (
            'En <span style="color: {cP}; font-weight: 600;">(P) adultos del SUS con enfermedades '
            'cardiometabólicas</span>, ¿cómo se asocian '
            '<span style="color: {cE}; font-weight: 600;">(E) el acceso previo a la farmacia de alto '
            'costo (CEAF) y al cuidado ambulatorio</span>, '
            '<span style="color: {cC}; font-weight: 600;">(C) en comparación con pacientes sin ese '
            'seguimiento</span>, con '
            '<span style="color: {cO}; font-weight: 600;">(O) el riesgo de ingresar al 5% de mayor '
            'gasto cardiovascular, el costo total y la mortalidad hospitalaria</span> '
            '<span style="color: {cT}; font-weight: 600;">(T) en los dos años siguientes '
            '(2024-2025 vs. 2022-2023)</span>?'
        ),
        "compacto_bi": "mil M",
        "compacto_mi": "M",
        "compacto_mil": "mil",
        "nao_disponivel": "N/D",
        "nao_aplicavel": "N/A",
        "sim": "Sí",
        "nao": "No",
        "sufixo_mes": "/mes",
        "ligacao_a": " a ",
        "box1_titulo": "¿Qué queremos investigar?",
        "box1_caption": "Bajo restricción presupuestaria del SUS (EC 95 y LC 200), evitar hospitalizaciones cardiovasculares prevenibles libera presupuesto finito para el cuidado ambulatorio oportuno.",
        "box2_titulo": "¿Qué encontramos?",
        "box2_corpo": "En el recorte activo, **{reg} dejan el Top 5%**, con una caída efectiva del gasto medio de **{gbase} a {gout}/paciente** (solo {pers} persisten). Casi el 60% del gasto futuro en la cohorte nacional ({pct_inc} en el recorte actual; {n_inc} nuevos ingresantes) proviene de quienes no estaban en el Top 5%, grupo con menor acceso previo al CEAF (OR = {or_ceaf}).",
        "box3_titulo": "¿Qué significa esto en la práctica?",
        "box3_corpo": "Seguir solo a los egresados costosos alcanza menos del 5% del gasto futuro. Buscar activamente a los **{n_inc} pacientes en riesgo** antes de la UCI (señales: UPA >= 3x, internación previa y ausencia en CEAF) y agilizar el acceso al CEAF potencialmente evita hospitalizaciones graves y muertes (ahorro potencial estimado de {econ} por caso evitado).",
        "caption_escopo_dinamico": "**Alcance dinámico:** los indicadores y gráficos de esta página se actualizan según el Recorte Clínico y los Filtros Laterales.",
        "kpi1_label": "Pacientes en el Recorte (2022-2025)",
        "kpi1_delta": "{pct} activos en 2024-2025 ({ativos} / {total})",
        "kpi1_help": "Total de adultos vivos al 31/12/2023 que cumplen con los filtros activos. La línea inferior muestra la tasa de seguimiento: cuántos volvieron a tener atención ambulatoria (SIA) u hospitalización (SIH) en 2024-2025.",
        "kpi2_label": "Salida del Top 5% vs. Nuevos Ingresantes",
        "kpi2_value": "{pct} salieron",
        "kpi2_delta": "Persistencia: {pers} ({n_pers}/{n_top5}) | Nuevos ingresantes: {n_inc}",
        "kpi2_help": "Muestra la dinámica del Top 5% (el 5% de mayor gasto CV). Entre quienes estaban en el Top 5% en 2022-2023, la mayoría salió en 2024-2025 (regresión a la media) con caída real del gasto medio (en Brasil: de R$ 19.806 a R$ 949/pac, mediana R$ 10, por debajo de la media general de R$ 2.001). También indica cuántos nuevos ingresantes entraron al Top 5%.",
        "kpi3_rotulo_exato": "Cuantil exacto",
        "kpi3_rotulo_ponderado": "Cuantil ponderado",
        "kpi3_detalhe_geral": "Mediana {med} (RIC {iiq}, {rot}) | {sih} SIH",
        "kpi3_detalhe_subgrupo": "CV total subgrupo: {cv} | Mediana recorte {med} ({rot})",
        "kpi3_label": "Gasto CV 2024-2025 ({recorte})",
        "kpi3_help": "Gasto total del SUS en 2024-2025 sumando hospitalizaciones (SIH) y atención ambulatoria de alta complejidad (SIA). La mediana refleja al paciente típico (50% gasta menos) y el RIC muestra la dispersión del 50% central.",
        "kpi4_label": "Mortalidad CV Intrahosp. (2024-2025)",
        "kpi4_delta": "{obitos} defunciones / {total} pac | {aihs} AIHs por 100 pac",
        "kpi4_help": "Proporción de pacientes del recorte con fallecimiento registrado durante hospitalización cardiovascular en SIH/SUS en 2024-2025 (no incluye fallecimientos fuera del hospital). AIHs por 100 pac indica el volumen de hospitalizaciones por cada 100 pacientes.",
        "caption_resumo_kpis": "Recorte activo: {recorte} | Top 5% basal: {n_top5} pacientes | Nuevos ingresantes incidentes al Top 5% en 2024-2025: {n_inc} ({pct_inc} de los no-Top 5% basales) | Días de UCI CV: {uti}",
        "subtitulo_pareto_composicao": "Concentración de Pareto y Composición del Gasto (Hospitalario vs. Ambulatorio)",
        "info_pareto_composicao": (
            "**Qué muestran estos dos gráficos en la práctica:**\n"
            "- **Concentración extrema:** una minoría del **5% de los pacientes** concentra más del **60%** de todo el gasto cardiovascular en el SUS.\n"
            "- **Origen hospitalario:** la mayor parte de la cuenta futura nace de internaciones hospitalarias (barras azules del SIH) y no del seguimiento ambulatorio continuo (SIA).\n"
            "- **Foco preventivo:** esos picos se concentran en nuevos ingresantes agudos que pueden ser detectados antes de la hospitalización."
        ),
        "grafico_pareto_vazio": "Curva de Pareto (sin datos disponibles)",
        "grafico_pareto_titulo": "Curva de Pareto: {recorte} ({regiao})",
        "grafico_pareto_hover": "<b>{periodo}</b><br>Top %{{x}}% de los pacientes<br>Concentran %{{y:.1f}}% del gasto<extra></extra>",
        "grafico_pareto_igualdade": "Igualdad teórica",
        "grafico_pareto_anot_top5": "Top 5% = {pct}",
        "grafico_pareto_eixo_x": "Porcentaje acumulado de pacientes más costosos (%)",
        "grafico_pareto_eixo_y": "Porcentaje acumulado del gasto (%)",
        "grafico_comp_vazio": "Composición Hospitalaria vs. Ambulatoria",
        "grafico_comp_titulo": "Composición del Gasto CV (2024-2025): Hospitalario vs. Ambulatorio",
        "grafico_comp_sih_nome": "Hospitalario (SIH/SP deduplicado)",
        "grafico_comp_sih_txt": "{pct} SIH",
        "grafico_comp_sih_hover": "<b>%{x}</b><br>Gasto Hospitalario (SIH): R$ %{customdata[0]:,.2f}<br>Pacientes (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_sia_nome": "Ambulatorio (SIA alta complejidad)",
        "grafico_comp_sia_txt": "{pct} SIA",
        "grafico_comp_sia_hover": "<b>%{x}</b><br>Gasto Ambulatorio (SIA): R$ %{customdata[0]:,.2f}<br>Pacientes (N): %{customdata[1]:,}<extra></extra>",
        "grafico_comp_eixo_y": "Gasto Cardiovascular 2024-2025 (R$ millones)",
        "grafico_comp_eixo_x": "Trayectoria Económica (2022-2023 -> 2024-2025)",
        "grafico_traj_gasto_vazio": "Dinámica de Trayectorias: Gasto Medio",
        "grafico_traj_gasto_titulo": "Regresión a la Media y Transición: Gasto Medio CV por Paciente",
        "grafico_traj_gasto_base": "Línea de Base (2022-2023)",
        "grafico_traj_gasto_base_hover": "<b>%{x}</b><br>Base (2022-2023): R$ %{y:,.2f}/pac<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_seg": "Seguimiento (2024-2025)",
        "grafico_traj_gasto_seg_hover": "<b>%{x}</b><br>Seguimiento medio (2024-2025): R$ %{y:,.2f}/pac<br>Mediana exacta CV: R$ %{customdata[1]:,.2f}/pac<br>N = %{customdata[0]:,}<extra></extra>",
        "grafico_traj_gasto_eixo_y": "Gasto CV medio por paciente (R$)",
        "grafico_traj_gasto_eixo_x": "Trayectoria Longitudinal",
        "grafico_traj_mort_vazio": "Mortalidad Intrahospitalaria por Trayectoria",
        "grafico_traj_mort_titulo": "Mortalidad Intrahospitalaria CV (2024-2025) por Trayectoria",
        "grafico_traj_mort_hover": "<b>%{x}</b><br>Mortalidad CV intrahosp: %{y:.2f}%<br>Defunciones / Pacientes: %{customdata[0]:,} / %{customdata[1]:,}<br>Internaciones/paciente: %{customdata[2]:.2f}<extra></extra>",
        "grafico_traj_mort_eixo_y": "Mortalidad Intrahospitalaria CV (%)",
        "grafico_traj_mort_eixo_x": "Trayectoria Longitudinal",
        "grafico_anual_vazio": "Serie Anual (sin datos)",
        "grafico_anual_titulo": "Serie Anual (2022-2025): Concentración de Pareto vs. Persistencia ({recorte}, {regiao})",
        "grafico_anual_top10": "Concentración Top 10% (%)",
        "grafico_anual_top5": "Concentración Top 5% (%)",
        "grafico_anual_top1": "Concentración Top 1% (%)",
        "grafico_anual_pers": "Persistencia Top 5% en el año siguiente (%)",
        "grafico_anual_pers_hover": "Año origen: %{x}<br>Persistencia en Top 5% al año siguiente: %{y:.1f}%<extra></extra>",
        "grafico_anual_eixo_y": "Porcentaje (%)",
        "grafico_anual_eixo_x": "Año de competencia (2022 a 2025)",
        "grafico_eq_vazio": "Comparación por Estrato",
        "grafico_eq_ceaf_0": "Sin CEAF Cardioprotector",
        "grafico_eq_ceaf_1": "Con CEAF Cardioprotector",
        "grafico_eq_upa_0": "Menos de 3 UPAs (2022-2023)",
        "grafico_eq_upa_1": "Uso Frecuente UPA >= 3",
        "grafico_eq_inc": "Ingreso Incidente al Top 5% (%)",
        "grafico_eq_inc_hover": "<b>%{x}</b><br>Incidente Top 5%: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_mort": "Mortalidad Intrahospitalaria CV (%)",
        "grafico_eq_mort_hover": "<b>%{x}</b><br>Mortalidad CV: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>",
        "grafico_eq_titulo": "Riesgo Incidente en Top 5% y Mortalidad por {eixo}",
        "grafico_eq_eixo_y": "Tasa (%)",
        "grafico_uf_vazio": "Proporcionalidad por Estado (UF): Gasto Medio por Paciente vs. Cobertura Basal de CEAF",
        "grafico_uf_titulo": "Proporcionalidad por UF: Gasto Medio por Paciente vs. Cobertura Basal de CEAF (tamaño = raíz de N)",
        "grafico_uf_hover": "<b>%{customdata[0]}</b> (%{customdata[1]})<br>Pacientes: %{customdata[2]} (%{customdata[3]} de la muestra)<br>Gasto Medio por Paciente: %{customdata[4]}<br>Gasto Bruto (2024-2025): %{customdata[5]}<br>Componente Hospitalario (SIH): %{customdata[6]}<br>Cobertura Basal CEAF: %{customdata[7]}<br>Incidencia Top 5%: %{customdata[8]}<br>Mortalidad CV: %{customdata[9]}<extra></extra>",
        "grafico_uf_media_gasto": "Media nacional ponderada: {valor}/pac",
        "grafico_uf_media_ceaf": "Media nacional CEAF: {valor}",
        "grafico_uf_eixo_x": "Cobertura Basal de CEAF Cardioprotector (%)",
        "grafico_uf_eixo_y": "Gasto Cardiovascular Medio por Paciente (R$)",
        "grafico_uf_gasto_bruto": "R$ {valor} M",
        "grafico_sim_cat1": "Ahorro Bruto (Gastos Evitados)",
        "grafico_sim_cat2": "Costo de la Intervención / Navegación",
        "grafico_sim_cat3": "Ahorro Neto Estimado",
        "grafico_sim_hover": "<b>%{x}</b><br>Valor: %{text}<extra></extra>",
        "grafico_sim_titulo": "Balance Financiero Potencial Estimado (Escenario Simulado en el SUS)",
        "grafico_sim_eixo_y": "Impacto Financiero Potencial (R$ millones)",
        "grafico_lit_cat1": "Persistencia en el Top 5% (%)",
        "grafico_lit_cat2": "Concentración de Gasto en el Top 5% (%)",
        "grafico_lit_intl_nome": "Literatura Internacional (Wammes et al., 2018)",
        "grafico_lit_intl_txt1": "36,0% (rango 24% a 48% con APS)",
        "grafico_lit_intl_cd1": "Punto medio del rango 24% a 48% en redes con APS",
        "grafico_lit_intl_cd2": "Concentración de referencia en Top 5% con APS",
        "grafico_lit_sus_nome": "Cohorte SUS Nexus CV (SIA+SIH)",
        "grafico_lit_sus_txt1": "7,2% (sin APS)",
        "grafico_lit_sus_cd1": "Persistencia bienal (7,17%) en alta complejidad (SIA+SIH sin APS)",
        "grafico_lit_sus_cd2": "Concentración del gasto CV (64,58%) en el Top 5%",
        "grafico_lit_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
        "grafico_lit_titulo": "Cohorte SUS (Nexus CV) vs. Referente Internacional (Wammes et al., 2018)",
        "grafico_lit_eixo_x": "Porcentaje (%)",
        "grafico_farm_cat1": "Dapagliflozina (I50): Empeoramiento / Top 5%",
        "grafico_farm_cat2": "Clopidogrel (I20-I25): Eventos / Top 5%",
        "grafico_farm_cat3": "Atorvastatina (I20-I25): Eventos / Top 5%",
        "grafico_farm_cat4": "Sacubitril/Vals. (I50): Muerte CV",
        "grafico_farm_cat5": "Sacubitril/Vals. (I50): Hosp. / Top 5%",
        "grafico_farm_trials_nome": "Ensayos Clínicos / Metaanálisis (HR o RR)",
        "grafico_farm_trials_txt1": "0,70 (con/sin DM2)",
        "grafico_farm_trials_txt3": "0,82 (rango 0,78 a 0,85)",
        "grafico_farm_trials_cd1": "DAPA-HF (McMurray et al., NEJM 2019): empeoramiento de IC o muerte CV",
        "grafico_farm_trials_cd2": "CURE Trial (Yusuf et al., NEJM 2001): eventos CV mayores",
        "grafico_farm_trials_cd3": "CTT Collaboration (Lancet 2010): menor riesgo por mmol/L de LDL-C",
        "grafico_farm_trials_cd4": "PARADIGM-HF (McMurray et al., NEJM 2014): muerte cardiovascular",
        "grafico_farm_trials_cd5": "PARADIGM-HF (McMurray et al., NEJM 2014): hospitalización por IC",
        "grafico_farm_sus_nome": "Cohorte SUS Nexus (OR Overlap Weights ATO)",
        "grafico_farm_sus_txt1": "1,33 (no concluyente; IC 0,80 a 2,19)",
        "grafico_farm_sus_txt2": "0,23 (IC 0,20 a 0,26)",
        "grafico_farm_sus_txt3": "0,88 (IC 0,79 a 0,98)",
        "grafico_farm_sus_txt4": "0,83 (IC 0,72 a 0,95)",
        "grafico_farm_sus_txt5": "0,80 (IC 0,71 a 0,89)",
        "grafico_farm_sus_cd1": "Subgrupo I50 + DM2 en 2022-23 (IC 95%: 0,80 a 2,19; p = 0,27, no concluyente; 131 eventos; 0/49.193 sin DM2 en PCDT 22-23)",
        "grafico_farm_sus_cd2": "Subgrupo I20-I25 (Razón de Momios OR = 0,2259 para Top 5%; asociación combinada al seguimiento)",
        "grafico_farm_sus_cd3": "Subgrupo I20-I25 (OR = 0,8792 para Top 5%; OR muerte CV = 0,8517)",
        "grafico_farm_sus_cd4": "Subgrupo I50 (OR = 0,8256 para muerte cardiovascular intrahospitalaria)",
        "grafico_farm_sus_cd5": "Subgrupo I50 (OR = 0,7968 para ingreso/permanencia en el Top 5%)",
        "grafico_farm_hover": "<b>%{fullData.name}</b><br>%{y}: %{x:.3f}<br>%{customdata}<extra></extra>",
        "grafico_farm_titulo": "Farmacoeconomía en el SUS vs. Ensayos Clínicos Pivote",
        "grafico_farm_nulidade": "Nulidad (1,0)",
        "grafico_farm_eixo_x": "Razón de Riesgo / Momios (HR, RR u OR)",
        "p2_caption_escopo": "**Alcance dinámico:** responde al Recorte Clínico y a los Filtros Laterales.",
        "p2_subtitulo_dinamica": "Dinámica de las 4 Trayectorias: Gasto Medio y Mortalidad Intrahospitalaria",
        "p2_info_trajetorias": (
            "**Salida del Top 5% vs. nuevos ingresantes:**\n"
            "- **Alta rotación:** en el recorte activo, el **{reg}** de los pacientes del Top 5% basal salió del grupo de mayor costo (persistencia de solo **{pers}**).\n"
            "- **Caída real del gasto:** quienes salieron redujeron su gasto medio de **{gbase}** a **{gout}/paciente** (mediana de **{med}**, por debajo de la media general de {gmedia}).\n"
            "- **Motor del costo futuro:** los nuevos ingresantes concentran el **{pct_inc}** del gasto en el bienio siguiente y alta mortalidad intrahospitalaria."
        ),
        "tab_traj_col_traj": "Trayectoria",
        "tab_traj_col_pac": "Pacientes (N)",
        "tab_traj_col_pct_coorte": "% Cohorte",
        "tab_traj_col_gasto_base": "Gasto Medio Base CV",
        "tab_traj_col_gasto_out": "Gasto Medio 24-25 CV",
        "tab_traj_col_mediana": "Mediana CV 24-25",
        "tab_traj_col_pct_gasto": "% del Gasto 24-25",
        "tab_traj_col_obitos": "Defunciones CV (n)",
        "tab_traj_col_mort": "Mortalidad CV",
        "tab_traj_col_aihs": "AIHs / Pac",
        "p2_subtitulo_anual": "Evolución Anual (2022-2025) y Comparación por Perfil / Acceso a CEAF",
        "p2_caption_serie_uf": "Nota de alcance de la serie anual: con filtros demográficos o por UF activos, la curva anual inferior refleja el agregado General / Macrorregión ({regiao}).",
        "p2_label_eixo": "Eje de comparación (riesgo incidente y mortalidad)",
        "p2_help_eixo": "Elija qué dimensión demográfica o asistencial comparar en cuanto al ingreso al Top 5% y la mortalidad intrahospitalaria CV.",
        "p2_info_anual": (
            "**Lectura práctica de la serie anual y perfiles de riesgo:**\n"
            "- **Concentración sostenida:** todos los años, el Top 5% concentra más del **60%** del gasto, pero pocos pacientes permanecen en la cima de un año a otro.\n"
            "- **Señales de alerta previas:** pacientes sin acceso previo a CEAF o con uso frecuente de UPA (**>= 3 visitas**) presentan mayor ingreso incidente al Top 5% y mayor mortalidad hospitalaria."
        ),
        "p3_caption_escopo": "**Alcance dinámico:** acompaña al Recorte Clínico y los Filtros Laterales.",
        "p3_subtitulo": "Proporcionalidad por UF: Gasto Medio por Paciente vs. Cobertura Preventiva (CEAF)",
        "p3_info": (
            "**Destacados por estado (Gasto bruto vs. proporcionalidad):**\n"
            "- **Volumen vs. gasto por paciente:** São Paulo lidera el gasto bruto (**R$ 310,1 millones**, 40,2% de la muestra), pero ocupa el **puesto 19** por paciente (**R$ 1.675**), respaldado por la mayor cobertura basal de CEAF (**29,6%**).\n"
            "- **Brecha preventiva y peso hospitalario:** estados con baja cobertura CEAF muestran mayor gasto proporcional y dependencia hospitalaria (SIH), como **SC (R$ 3.183/pac; 5,7% CEAF)** y **RN (R$ 3.259/pac; 8,1% CEAF)** frente a **CE (R$ 1.078/pac; 25,4% CEAF)**.\n"
            "- **Correlación entre los 27 estados:** mayor cobertura CEAF se correlacionó con menor mortalidad CV (**Spearman rho = -0,3938, p = 0,0421**).\n"
            "- **Robustez nacional (460.627 adultos):** la asociación protectora se mantuvo consistente tras ajustar por efectos fijos de los 27 estados (**OR = 0,5546; p < 0,0001**), considerando diferencias estatales SIA/SIH."
        ),
        "p4_caption_escopo": "**Alcance dinámico:** utiliza los datos reales del Recorte Clínico y los Filtros Laterales seleccionados.",
        "p4_subtitulo": "Simulador Interactivo de Impacto Presupuestario en el SUS (Escenarios)",
        "p4_caption_como_usar": "Cómo usar los 4 controles: (1) seleccione el grupo objetivo de la estrategia, (2) ajuste la reducción hipotética de nuevos ingresantes al Top 5%, (3) defina el costo mensual de búsqueda activa/navegación por paciente y (4) elija la duración del programa en meses. Para probar el escenario de mayor retorno clínico-financiero, seleccione Enfermedad Isquémica (I20-I25) arriba y mantenga Alto riesgo: UPA frecuente (>= 3) sin CEAF.",
        "p4_label_estrategia": "Estrategia de focalización del programa",
        "p4_help_estrategia": "Define qué subgrupo de pacientes sin historial de Top 5% en línea de base recibiría acompañamiento ambulatorio activo en este escenario simulado.",
        "p4_label_reducao": "Reducción en ingreso Top 5% (%)",
        "p4_help_reducao": "Porcentaje hipotético de nuevos casos extremos (ingresantes al Top 5%) evitados con la estrategia preventiva.",
        "p4_label_custo": "Costo navegación (R$/pac/mes)",
        "p4_help_custo": "Costo mensual estimado por paciente acompañado (búsqueda activa, consultas y vinculación al tratamiento en CEAF).",
        "p4_label_meses": "Duración del acompañamiento (meses)",
        "p4_help_meses": "Duración del programa preventivo simulado (en meses), usada para calcular el costo total del acompañamiento.",
        "p4_kpi1_titulo": "Público Objetivo Acompañado",
        "p4_kpi1_delta": "{n} ingresantes esperados sin intervención",
        "p4_kpi1_help": "Total de pacientes elegibles según el criterio seleccionado y cuántos nuevos casos Top 5% ocurrirían sin intervención.",
        "p4_kpi2_titulo": "Ingresantes Top 5% Evitados",
        "p4_kpi2_delta": "{n} hospitalizaciones evitables",
        "p4_kpi2_help": "Número estimado de pacientes que dejarían de ingresar al Top 5% en este escenario y volumen correspondiente de internaciones (SIH) evitables.",
        "p4_kpi3_titulo": "Ahorro Bruto vs. Costo",
        "p4_kpi3_delta": "Costo programa: {custo} (ROI {roi}x)",
        "p4_kpi3_help": "Ahorro potencial estimado en gastos evitados antes de descontar el costo del acompañamiento, frente a la inversión total y al retorno (ROI).",
        "p4_kpi4_titulo": "Ahorro Neto Estimado",
        "p4_kpi4_delta": "Punto de equilibrio: {eq}/pac/mes",
        "p4_kpi4_help": "Diferencia entre el ahorro potencial estimado y el costo total del programa simulado. El punto de equilibrio es el costo mensual máximo por paciente para que el programa se autofinancie.",
        "p4_info_economia": (
            "**Cómo leer el Ahorro Neto Estimado (escenario simulado):**\n"
            "- **Ahorro por caso evitado:** cada ingreso al Top 5% evitado genera un ahorro potencial estimado de **{inc}** en el bienio.\n"
            "- **Costo sobre toda la cohorte vigilada:** el gasto de navegación recae sobre todos los **{alvo} pacientes** monitoreados.\n"
            "- **Regla de equilibrio:** cuando el costo mensual simulado (**{custo_mes}/pac/mes**) supera el punto de equilibrio (**{eq}/pac/mes**), el saldo neto resulta negativo, mostrando por qué priorizar mayor riesgo es indispensable."
        ),
        "p4_expander_s6": "Referencia Oficial S6: Escenarios Nacionales (BIA y Sensibilidad BPS)",
        "p4_caption_escopo_s6": "**Alcance fijo nacional** (cohorte completa de 460.627 adultos; no cambia con los filtros laterales).",
        "p4_caption_base_s6": "Línea de base nacional (21.380 ingresantes incidentes): gasto medio de {g_inc} vs. {g_est} en estables (ahorro potencial estimado de {econ} por caso evitado en escenarios simulados).",
        "p4_subtitulo_bia": "**Escenarios Oficiales Simulados (BIA: Reducción de Ingreso Incidente)**",
        "p4_subtitulo_bps": "**Sensibilidad Externa BPS / CONITEC (Dapagliflozina vl_apres = 0)**",
        "p5_info_escopo": "**Alcance fijo nacional:** estos modelos estadísticos ajustados y comparaciones con la literatura fueron estimados sobre la cohorte nacional completa (n = 460.627) y no varían con los filtros laterales.",
        "p5_subheader": "Evidencias Estadísticas Ajustadas y Literatura Científica",
        "p5_info_aguardando": "Esperando la publicación de dados/deploy/resultados_estatisticos.json por el módulo analítico (src/analytics/). Una vez disponible, esta sección mostrará automáticamente las pruebas de especificación (Park Modificado, Pregibon, AUC-ROC, Brier) y las estimaciones de Logit Multinomial, Modelo en Dos Partes y subgrupos I20-I25 e I50.",
        "p5_info_sem_chaves": "Archivo resultados_estatisticos.json cargado, pero sin las claves estándar de especificación o modelos. Verifique el esquema esperado en dados/deploy/resultados_estatisticos.json.",
        "p5_subtitulo_lit": "### Comparación de los Principales Hallazgos con la Literatura Científica",
        "p5_caption_lit": "Síntesis estructurada entre referentes internacionales y brasileños (concentración en Top 5%, regresión a la media, predicción y calibración de ingreso incidente, ensayos clínicos pivote, seguimiento clínico y restricción fiscal) y los resultados de la cohorte SUS Nexus.",
        "p5_info_lit_1": (
            "**Cómo leer (Concentración y Persistencia):**\n"
            "- **Mayor concentración en la cima:** en la alta complejidad del SUS (SIA+SIH sin Atención Primaria), el Top 5% concentra el **64,6%** del gasto (vs. ~55% en Wammes et al., 2018).\n"
            "- **Menor persistencia bienal:** solo el **7,2%** sigue en el Top 5% (vs. 24% a 48% en literatura), pues los picos agudos hospitalarios regresan a la media."
        ),
        "p5_info_lit_2": (
            "**Cómo leer (Farmacoeconomía vs. Ensayos Pivote):**\n"
            "- **Regla visual:** valores **menores a 1,0** (a la izquierda de la línea discontinua) indican menor riesgo observado; cuando el IC 95% cruza **1,0**, el resultado es **no concluyente**.\n"
            "- **Convergencia clínica:** **Sacubitril/Valsartán (I50)** y **Atorvastatina (I20-I25)** convergen directamente con PARADIGM-HF y CTT.\n"
            "- **Efecto combinado:** **Clopidogrel (I20-I25)** une la protección del fármaco a la vinculación ambulatoria continua (vs. CURE).\n"
            "- **Por qué Dapagliflozina (1,33; IC 0,80 a 2,19; p = 0,27) es no concluyente:** a diferencia del CEAF agregado (**OR = 0,51**), en 2022-2023 el protocolo restringió su uso a diabéticos (0/49.193 sin DM2), dejando muestra pequeña en IC+DM2 (4.223 pacientes; 131 eventos) y expansión posterior a 118,5 mil usuarios en 2024-2025 en el grupo control."
        ),
        "p5_exp_spec": "Detalle Técnico: Especificación y Validación ({n})",
        "p5_cap_spec": "Pruebas formales de especificación empírica: Park Modificado, Pregibon, validación 70/30 (AUC-ROC = discriminación; Brier = precisión probabilística) y balance SMD entre grupos (IPTW/ATO).",
        "p5_exp_m1_m2": "Detalle Técnico: Logit y Modelo en Dos Partes ({n})",
        "p5_cap_m1_m2": "Efectos marginales medios (AME en puntos porcentuales), razones de momios (OR < 1 indica menor riesgo observado) y diferencias ajustadas en reales vía Two-Part G-computation.",
        "p5_exp_m3": "Detalle Técnico: Subgrupos I20-I25 e I50 ({n})",
        "p5_cap_m3": "Farmacoeconomía observacional estratificada por indicación clínica (I20-I25 e I50) comparando modelo multivariable, IPTW y Overlap Weights (ATO) para equilibrar la gravedad basal.",
        "p5_exp_sens": "Detalle Técnico: Sensibilidades S1-S6 ({n})",
        "p5_cap_sens": "Sensibilidades obligatorias S1-S6: costo por mes vivo, sobrevivientes, rastreables 24-25, 14 grupos + diálisis, IMC (MNAR), BIA y BPS.",
        "res_ceaf_nacional": "en la cohorte nacional, solo el {pct} de los ingresantes retiraba cardioprotectores en el CEAF (farmacia de alto costo del SUS) en la línea de base",
        "res_ceaf_recorte": "solo el {pct} retiraba cardioprotectores en el CEAF (farmacia de alto costo del SUS) en la línea de base",
        "res_c1_titulo": "1. Salida del Top 5%, Caída Real del Gasto y Nuevos Ingresantes",
        "res_c1_destaque": "{reg} dejan el Top 5% | Gasto medio cae de {gbase} a {gout}/pac",
        "res_c1_corpo": "Solo el {pers} persiste en el Top 5% entre bienios. Quienes salen muestran una caída efectiva del gasto medio de {gbase} a {gout}/paciente (mediana {med}, por debajo de la media general de {gmedia}), confirmando un retorno real al bajo costo. En cambio, los {n_inc} nuevos ingresantes explican el {pct_inc} del gasto CV en 2024-2025 ({soma_inc}), y {ceaf_obs}.",
        "res_c1_rodape": "Mirar solo el gasto pasado pierde a la gran mayoría de los próximos casos graves.",
        "res_txt_clop": "Clopidogrel en I20-I25 se asoció con menor chance de entrar al Top 5% (OR = {or_top5}), menor chance de muerte CV (OR = {or_obt}) y menor gasto ({gasto})",
        "res_txt_sacub": "Sacubitril/Valsartán en I50 se asoció con menor chance de entrar al Top 5% (OR = {or_top5}) y menor chance de muerte CV (OR = {or_obt})",
        "res_c2_destaque_ic": "Sacubitril (I50): OR {or_sacub} | Clopidogrel (I20-I25): OR {or_clop}",
        "res_c2_corpo_ic": "En el foco {sub} (grupos comparables bajo ponderación ATO), {sacub}. En paralelo, {clop}.",
        "res_c2_destaque_geral": "Clopidogrel (I20-I25): OR {or_clop} | Sacubitril (I50): OR {or_sacub}",
        "res_c2_corpo_geral": "En subgrupos clínicamente comparables (ponderación ATO): {clop}. Además, {sacub}.",
        "res_c2_titulo": "2. Asociaciones Clínico-Económicas en el Mundo Real",
        "res_c2_rodape": "El uso de terapia cardioprotectora en CEAF se asoció con menor riesgo de desenlace crítico y menor presión hospitalaria.",
        "res_c3_titulo": "3. Traducción Práctica para el SUS",
        "res_c3_destaque": "Detectar riesgo antes de la 1ª internación de alto costo",
        "res_c3_corpo": "En lugar de seguir solo a quienes ya gastaron mucho, los equipos pueden priorizar a los {n_inc} pacientes con mayor riesgo de nuevo pico ({taxa} de los no-Top 5% del recorte) mediante señales previas: UPA >= 3x, internación hospitalaria previa (SIH), IC/isquemia/enfermedad renal y ausencia en CEAF (ahorro potencial estimado de {econ} por caso evitado en escenarios simulados).",
        "res_c3_rodape": "La navegación ambulatoria oportuna puede ayudar a prevenir reingresos de alta complejidad.",
        "econ_c1_titulo": "1. Acceso CEAF y Subgrupos Homogéneos",
        "econ_c1_destaque": "Overlap Weights (ATO): max SMD = {smd}",
        "econ_c1_corpo": "Equilibrio exacto entre perfiles clínicos (desequilibrio SMD basal de hasta {smd_antes} reducido a {smd}; 100% < 0,10). Clopidogrel en I20-I25 se asoció con menor chance (OR = {or_clop_top5} para Top 5%, OR = {or_clop_obt} para muerte CV) y menor gasto ({gasto_clop}). Sacubitril/Valsartán en I50 presentó OR = {or_sacub_top5} (Top 5%) y OR = {or_sacub_obt} (muerte CV).",
        "econ_c1_rodape": "La comparación dentro de cada indicación atenúa el sesgo por gravedad.",
        "econ_c2_titulo": "2. Rigor Econométrico Validado Empíricamente",
        "econ_c2_destaque": "Park lambda = {lam} ({fam}) | AUC-ROC = {auc}",
        "econ_c2_corpo": "Two-Part GLM validado por la Prueba de Park Modificada (lambda = {lam}, {fam_full}, error estándar por UF) y Pregibon (eta^2 = {eta2}, p {p_preg}). En predicción fuera de muestra (holdout 70/30), logró AUC-ROC = {auc} y Brier = {brier}: en la calibración por deciles, el riesgo observado crece {razao} veces del 1er decil ({d1}) al 10o decil ({d10}, frente a {pred10} predicho).",
        "econ_c2_rodape": "Cero fuga temporal: predictores de 2022-2023 y desenlaces de 2024-2025.",
        "econ_c3_titulo": "3. Consistencia en 6 Sensibilidades (S1-S6)",
        "econ_c3_destaque": "Rastreables 24-25: {pct_rast} (n = {n_s3})",
        "econ_c3_corpo": "Resultados mantenidos tras censura por muerte (S1 costo/mes vivo; S2 sobrevivientes n = {n_s2}, regresión {reg_s2}), submuestra rastreable (S3: {pct_rast}, persistencia {pers_s3}), 14 grupos + diálisis (S4), IMC sin imputación (S5 MNAR) y BIA/BPS (S6).",
        "econ_c3_rodape": "Explore las 25 verificaciones y 127 estimaciones en las pestañas técnicas inferiores.",
        "bia_col_red": "Reducción Incidente Top 5%",
        "bia_col_evit": "Ingresantes Evitados (N)",
        "bia_col_bruta": "Ahorro Bruto (R$)",
        "bia_col_liq": "Ahorro Neto vs. Estable (R$)",
        "bia_col_pct": "% del Gasto CV 24-25",
        "bps_col_cen": "Escenario de Precio (Dapagliflozina 1A)",
        "bps_col_mensal": "Costo Mensual (R$)",
        "bps_col_imp_base": "Imputado Base 22-23 (R$)",
        "bps_col_imp_seg": "Imputado Seg. 24-25 (R$)",
        "bps_col_imp_ic": "Imputado IC I50 24-25 (R$)",
        "bps_col_acres": "Incremento sobre CV Nativo",
        "bps_col_ref": "Referencia Externa",
        "spec_col_mod": "Modelo / Etapa",
        "spec_col_teste": "Prueba / Métrica",
        "spec_col_est": "Estadístico",
        "spec_col_p": "valor p",
        "spec_col_interp": "Interpretación",
        "mod_col_sub": "Modelo / Subgrupo",
        "mod_col_var": "Variable / Contraste",
        "mod_col_est": "Estimación",
        "mod_col_ic": "IC 95%",
        "mod_col_p": "valor p",
        "mod_col_obs": "Observación",
        "prefix_m1": "Modelo 1",
        "prefix_m2": "Modelo 2",
        "prefix_subgrupo": "Subgrupo ",
        "prefix_sensibilidade": "Sensibilidad ",
        "spec_p1_metrica": "Parte 1 Logit (Prob. Gasto > 0)",
        "spec_p1_est": "AUC-ROC {auc} | Brier {brier} | Pseudo-R2 {r2}",
        "spec_p1_interp": "N = {n} ({ev} con gasto > 0)",
        "spec_park_metrica": "Prueba de Park Modificada",
        "spec_park_est": "lambda = {lam} (EE {se}; IC 95%: {ic})",
        "spec_park_interp": "Familia seleccionada: {fam} (clúster UF)",
        "spec_preg_metrica": "Prueba de Pregibon (Enlace Log)",
        "spec_preg_est": "eta^2 = {eta} (z = {z})",
        "spec_preg_interp": "Diagnóstico de especificación de la función de enlace log en Parte 2 GLM",
        "spec_m1a_mod": "Modelo 1a: Logit Multinomial (4 Trayectorias)",
        "spec_m1a_met": "Ajuste Global y Convergencia",
        "spec_m1a_est": "Pseudo-R2 {r2} | AIC {aic}",
        "spec_m1a_interp": "N = {n}, {cl} clústeres UF, convergencia = {conv}",
        "mod_m1a_sub": "Modelo 1a: Logit Multinomial (AME)",
        "mod_m1a_cls_inc": "Incidente Nuevo Top 5%",
        "mod_m1a_cls_pers": "Persistente Top 5%",
        "mod_m1a_obs": "EE clúster UF = {se} p.p.",
        "spec_m1b_holdout_mod": "Modelo 1b: Logit Ingreso Top 5% (Holdout 70/30)",
        "spec_m1b_holdout_met": "AUC-ROC y Puntaje de Brier (Prueba)",
        "spec_m1b_holdout_est": "AUC-ROC {auc} | Brier Score {brier}",
        "spec_m1b_holdout_interp": "Prueba N = {n} ({ev} incidentes); Entrenamiento AUC {auc_tr}",
        "spec_m1b_sob_mod": "Modelo 1b: Logit Ingreso Top 5% (En Riesgo)",
        "spec_m1b_sob_met": "Discriminación In-Sample y EPV",
        "spec_m1b_sob_est": "AUC-ROC {auc} | Brier {brier} | EPV {epv}",
        "spec_m1b_sob_interp": "N = {n} no-Top 5% basales ({ev} eventos)",
        "mod_m1b_sub": "Modelo 1b: Logit Binario Ingreso Top 5%",
        "mod_m1b_obs_or": "OR ajustada (clúster UF)",
        "spec_m2_mod": "Modelo 2: Two-Part Gasto CV",
        "spec_m2_p2_met": "Parte 2 GLM Log",
        "spec_m2_p2_est": "Deviance {dev} | AIC {aic}",
        "spec_m2_p2_interp": "{fam} sobre N = {n} positivos (Krinsky-Robb 200 sims)",
        "mod_m2_sub": "Modelo 2: Two-Part G-computation (R$)",
        "mod_m2_obs": "Expuesto {exp} vs. No exp. {nexp}",
        "sg_i20_i25": "Subgrupo I20-I25 (Enfermedad Isquémica)",
        "sg_i50": "Subgrupo I50 (Insuficiencia Cardíaca)",
        "drug_clopid": "Clopidogrel (CEAF)",
        "drug_atorva": "Atorvastatina (CEAF)",
        "drug_sacub": "Sacubitril/Valsartán (CEAF)",
        "drug_dapa": "Dapagliflozina (IC+DM2)",
        "spec_m3_mod": "Modelo 3: {sg}",
        "spec_m3_met": "Logits Multivariables (Top 5% y Muerte CV)",
        "spec_m3_est": "AUC Top5% {auc_ent} | AUC Muerte {auc_obt}",
        "spec_m3_interp": "N total = {n}; Muertes CV = {obt} ({taxa})",
        "spec_m3_ps_mod": "Modelo 3: {sg} - {drug}",
        "spec_m3_ps_met": "Puntaje de Propensión y Balance (IPTW / ATO)",
        "spec_m3_ps_est": "AUC PS {auc} | SMD max previo {antes} -> IPTW {iptw} / ATO {ato}",
        "spec_m3_ps_suporte": " | Soporte común IC+DM2 (base_dm=1)",
        "spec_m3_ps_interp": "N = {n} ({trat} tratados); ATO {pct} SMD < 0,10{nota}",
        "mod_m3_ent_mv": "{drug} | Ingreso Top 5% (Multivariable)",
        "mod_m3_ent_mv_obs": "N en riesgo = {n}",
        "mod_m3_obt_mv": "{drug} | Muerte Hosp. CV (Multivariable)",
        "mod_m3_tp_mv": "{drug} | Gasto CV Two-Part (Multivariable)",
        "mod_m3_obs_suporte": "Soporte común IC+DM2 (n=4.223)",
        "mod_m3_ent_met": "{drug} | Ingreso Top 5% ({met})",
        "mod_m3_obt_met": "{drug} | Muerte Hosp. CV ({met})",
        "mod_m3_tp_met": "{drug} | Gasto CV Two-Part ({met})",
        "sens_s1_lbl": "S1: Costo por Mes Vivo (2024-2025)",
        "sens_s2_lbl": "S2: Submuestra Sobrevivientes (n=443.135)",
        "sens_s3_lbl": "S3: Submuestra Rastreable 24-25 (n=443.302)",
        "sens_s4a_lbl": "S4a: 14 Grupos Cardiometabólicos",
        "sens_s4b_lbl": "S4b: Gasto CV + Diálisis (sia_at)",
        "spec_sens_met": "Park Modificada y Parte 1 AUC",
        "spec_sens_est": "lambda = {lam} | AUC {auc}",
        "mod_sens_sub": "Sensibilidad {lbl}",
        "mod_sens_s2_sub": "Sensibilidad S2: Submuestra Sobrevivientes",
        "mod_sens_s2_var": "Tasa de Persistencia Top 5% sin defunciones",
        "mod_sens_s2_obs": "Regresión a la media: {reg} (n={n})",
        "mod_sens_s3_sub": "Sensibilidad S3: Submuestra Rastreable",
        "mod_sens_s3_var": "Tasa de Persistencia Top 5% (activos 24-25)",
        "spec_s5_mod": "S5: Subcohorte IMC (sia_am MNAR)",
        "spec_s5_met": "Park Modificada y AUC-ROC",
        "spec_s5_est": "lambda = {lam} | AUC Top5% {auc_ent} | AUC Muerte {auc_obt}",
        "spec_s5_interp": "{fam} | n = {n} (sin imputación)",
        "mod_sens_s5_sub": "Sensibilidad S5: Subcohorte IMC (MNAR sia_am)",
        "mod_sens_s5_obs": "n = {n} usuarios sia_am",
        "mod_sens_s6_bia_sub": "Sensibilidad S6: Impacto Presupuestario (BIA)",
        "mod_sens_s6_bia_var": "Reducción {red} en incidentes Top 5%",
        "mod_sens_s6_bia_ic": "Bruta: {bruta}",
        "mod_sens_s6_bia_obs": "{evit} evitados ({pct} del gasto CV)",
        "mod_sens_s6_bps_sub": "Sensibilidad S6: Valoración BPS Dapagliflozina (1A)",
        "mod_sens_s6_bps_var": "{cen} ({mensal}/mes)",
        "mod_sens_s6_bps_ic": "IC I50: {ic_val}",
        "mod_sens_s6_bps_obs": "{acr} sobre CV nativo ({ref})",
        "p6_caption_escopo": "**Referencia metodológica y diccionario del estudio (alcance documental fijo).**",
        "ctx_expander_titulo": "Contexto Fiscal, Hipótesis Iniciales (H1 y H2) y Pregunta de Investigación (PECOT)",
        "ctx_subtitulo": "Contexto Fiscal, Hipótesis Iniciales (H1 y H2) y Pregunta de Investigación (PECOT)",
        "ctx_restricao_titulo": "**Restricción Fiscal del SUS y Origen de la Pregunta**",
        "ctx_restricao_b1": "- **Restricción presupuestaria:** Bajo el Techo de Gastos (EC 95/2016) y el Nuevo Marco Fiscal (LC 200/2023), la compresión del crecimiento real de los gastos primarios hace prioritario evitar hospitalizaciones cardiovasculares prevenibles, liberando presupuesto finito para atención ambulatoria oportuna (costo de oportunidad presupuestario).",
        "ctx_restricao_b2": "- **Duda inicial:** ¿Enfocar el presupuesto solo en quienes ya están en el Top 5% de gasto hoy (foto estática) resuelve el costo futuro, o el gasto del próximo bienio proviene de nuevos casos agudos hoy sin protección ambulatoria?",
        "ctx_hipoteses_titulo": "**Hipótesis Iniciales (H1 y H2)**",
        "ctx_h1": "- **H1 (Regresión a la media):** La mayoría del Top 5% actual es transitoria; la mayor fracción del gasto futuro nace de nuevos ingresantes incidentes provenientes del 95% de menor costo.",
        "ctx_h2": "- **H2 (Señal de acceso al CEAF):** La adherencia a medicamentos cardiovasculares del CEAF (farmacia de alto costo del SUS) se asocia con menor riesgo de hospitalizaciones extremas (SIH) y muerte intrahospitalaria en los estratos coronario (`I20-I25`) e insuficiencia cardíaca (`I50`).",
        "ctx_pecot_titulo": "**Pregunta de Investigación (PECOT)**",
        "conc_subtitulo": "Conclusión y Beneficios de la Metodología Nexus",
        "conc_sintese_titulo": "**Síntesis de los Hallazgos Clínicos y Económicos**",
        "conc_sintese_md": "- La mayoría de los pacientes en el Top 5% de gasto cardiovascular en `2022-2023` deja ese nivel en el bienio siguiente, mientras la mayor parte del costo futuro proviene de nuevos ingresantes agudos.\n- El seguimiento ambulatorio previo y la adherencia a medicamentos cardioprotectores en el CEAF (farmacia de alto costo del SUS) se asocian con menor riesgo de internaciones extremas y menor mortalidad intrahospitalaria en los estratos coronario (`I20-I25`) e insuficiencia cardíaca (`I50`).",
        "conc_beneficios_titulo": "**Beneficios de la Metodología Nexus para el Estudio**",
        "conc_beneficios_md": "- **Integración longitudinal con privacidad (LGPD):** sin identificación personal, el pareamiento determinístico longitudinal vinculó internaciones hospitalarias (SIH) y medicamentos de alto costo y atenciones ambulatorias (SIA) del mismo adulto a lo largo de 4 años (`2022 a 2025`).\n- **Visión de trayectoria imposible en tablas aisladas:** este encadenamiento permitió diferenciar quién permanece con gasto elevado de quién ingresa de forma aguda al Top 5%, superando la limitación de tablas administrativas anuales aisladas del SUS.",
        "met_expander_titulo": "Metodología General y Base de Datos Nexus",
        "met_p1_titulo": "**1) Base de Datos y Beneficios de la Metodología Nexus**",
        "met_p1_md": "- **Fuente y Citación Obligatoria:** {citacao}.\n- **Pareamiento Longitudinal:** la metodología Nexus Cardiometabólico integra, por pareamiento determinístico longitudinal y sin identificación personal (en conformidad con la LGPD), las hospitalizaciones (**SIH**) y los medicamentos de alto costo y atenciones ambulatorias (**SIA**) del mismo adulto durante 4 años (`2022 a 2025`), conformando la cohorte de **460.627 adultos** (18 años o más) activos en `2022-2023` y vivos al `31/12/2023`.\n- **Beneficio Analítico Decisivo:** al seguir la trayectoria del mismo paciente entre consultorio, farmacia especializada y hospital durante 4 años, la metodología Nexus permitió distinguir quién permanece costoso de quién ingresa de forma aguda al Top 5%, y vincular la terapia ambulatoria previa con el desenlace hospitalario futuro.",
        "met_p2_titulo": "**2) Tratamiento de Datos e Higiene Temporal**",
        "met_p2_md": "- **Deduplicación Hospitalaria (`sih_sp`):** cada internación se agrupa por episodio único (`atendimento_id`), evitando contar actos hospitalarios multiplicados en promedio **21,7 veces** por AIH.\n- **Separación Temporal Estricta (`dt_atend`):** todas las variables clínicas, asistenciales y de acceso a medicamentos provienen exclusivamente de la ventana basal (`2022-2023`), separadas de los desenlaces prospectivos (`2024-2025`).\n- **Control de Sesgo de Tiempo Inmortal:** exclusión de **6.348 defunciones** intrahospitalarias ocurridas hasta el `31/12/2023` en la línea de base.\n- **Resguardo Programático Anti-Leakage y LGPD:** validación automática con **67 verificaciones `assert`** garantizando cero fuga futura y cero reidentificación individual, operando en el tablero solo sobre el cubo agregado anónimo de **1,69 MB** en `dados/deploy/`.",
        "met_p3_titulo": "**3) Estrategia Estadística (3 Pilares)**",
        "met_p3_md": "- **Pilar 1 (Regresión Logística de Trayectorias y Riesgo):** Logit Multinomial para comparar las cuatro trayectorias económicas y Logit Binario con validación fuera de muestra (`70/30`), evaluado por `AUC-ROC`, Puntaje de Brier y calibración por deciles.\n- **Pilar 2 (Modelo en Dos Partes para Gastos):** combina Logit (probabilidad de gasto mayor que cero) y GLM Gamma/log (intensidad del gasto entre quienes tuvieron costo positivo), tratando el exceso de ceros y la fuerte asimetría de costos en salud.\n- **Pilar 3 (Estratificación Clínica y *Overlap Weights*):** evaluación separada dentro de los subgrupos de Enfermedad Isquémica (`I20-I25`) e Insuficiencia Cardíaca (`I50`), usando ponderación *Overlap Weights* (ATO) para equilibrar características basales observadas. Todos los hallazgos representan **asociación observacional**, sin carácter experimental.",
        "lim_expander_titulo": "Limitaciones Estructurales de los Datos (SIH/SIA y Nexus)",
        "lim_intro": "La lectura de los resultados debe considerar las siguientes fronteras estructurales de los sistemas administrativos del SUS (`SIH` y `SIA`) y de la construcción del recorte Nexus:",
        "lim_info_uf": (
            "**Nota sobre heterogeneidad estatal (27 UFs):**\n"
            "- **Tamaño muestral desigual:** estados menos poblados tienen menor número de pacientes observados y mayor variabilidad estadística.\n"
            "- **Prácticas de facturación SIA/SIH:** existen diferencias operativas estatales entre autorizaciones ambulatorias (`SIA/APAC`) e internaciones (`SIH`), lo que exige cautela al comparar tasas brutas entre estados."
        ),
        "dl_subtitulo": "Documentos Oficiales para Descarga (PDF)",
        "dl_artigo_titulo": "Artículo Científico Completo (Entregable A)",
        "dl_artigo_desc": "Estudio completo conforme a las guías RECORD/STROBE e ISPOR (16 páginas), con modelado econométrico, sensibilidades S1 a S6 y referencias verificadas.",
        "dl_artigo_btn": "Descargar Artículo Científico (PDF)",
        "dl_artigo_indisp": "Archivo PDF del artículo no encontrado en docs/.",
        "dl_poster_titulo": "Póster Científico A0 (Entregable A)",
        "dl_poster_desc": "Síntesis visual vectorial en formato A0 vertical (841 x 1.189 mm) con pregunta PECOT en colores, 4 KPIs, 3 gráficos y QR Code del tablero.",
        "dl_poster_btn": "Descargar Póster Científico A0 (PDF)",
        "dl_poster_indisp": "Archivo PDF del póster no encontrado en reports/poster/.",
        "glos_expander_titulo": "Glosario Buscable de Términos, Siglas y Variables",
        "glos_label_busca": "Buscar en el glosario",
        "glos_placeholder_busca": "Escriba una sigla, indicador o variable...",
        "glos_caption_count": "{n} término(s) encontrado(s) en el glosario (de {total} registrados).",
        "glos_col_cat": "Categoría",
        "glos_col_termo": "Término / Sigla",
        "glos_col_exp": "Explicación",
        "glos_cat_dim": "Dimensión del Cubo",
        "glos_cat_met": "Métrica del Cubo",
    },
}


def t(chave: str, idioma: str = IDIOMA_PADRAO, **kwargs: Any) -> str:
    """Retorna texto localizado com substituicao segura de placeholders."""
    lang = normalizar_idioma(idioma)
    template = TEXTOS[lang].get(chave)
    if template is None:
        template = TEXTOS[IDIOMA_PADRAO].get(chave, chave)
    return template.format(**kwargs) if kwargs else template


def obter_paginas_dashboard(idioma: str = IDIOMA_PADRAO) -> tuple[dict[str, str], ...]:
    """Retorna definicoes de paginas do dashboard no idioma selecionado."""
    return PAGINAS_DASHBOARD_I18N[normalizar_idioma(idioma)]


def obter_recortes_clinicos(idioma: str = IDIOMA_PADRAO) -> dict[str, str]:
    """Retorna rotulos dos 3 recortes clinicos principais no idioma selecionado."""
    return RECORTES_CLINICOS_I18N[normalizar_idioma(idioma)]


def obter_estrategias_simulador(idioma: str = IDIOMA_PADRAO) -> dict[str, str]:
    """Retorna rotulos das estrategias do simulador no idioma selecionado."""
    return ESTRATEGIAS_SIMULADOR_I18N[normalizar_idioma(idioma)]


def obter_eixos_equidade(idioma: str = IDIOMA_PADRAO) -> dict[str, str]:
    """Retorna rotulos dos eixos de comparacao na pagina de trajetorias."""
    return EIXOS_EQUIDADE_REGIONAL_I18N[normalizar_idioma(idioma)]


def traduzir_regiao(valor: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz nome de macrorregiao ou 'Brasil' preservando o valor bruto nas queries."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_REGIAO_I18N[lang].get(str(valor), str(valor))


def traduzir_sexo(valor: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz valor de sexo registrado no cubo para exibicao."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_SEXO_I18N[lang].get(str(valor), str(valor))


def traduzir_raca_cor(valor: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz categoria de raca/cor para exibicao."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_RACA_COR_I18N[lang].get(str(valor), str(valor))


def traduzir_periodo_pareto(valor: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz rotulo de periodo da curva de Pareto."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_PERIODO_PARETO_I18N[lang].get(str(valor), str(valor))


def traduzir_termo_econometrico(termo: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz termo patsy/statsmodels de modelos econometricos."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_TERMOS_I18N[lang].get(termo, termo)


def traduzir_termo_json(termo: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz termo vindo diretamente de resultados_estatisticos.json."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_TERMOS_JSON_I18N[lang].get(termo, termo)


def traduzir_cenario_bps(cenario: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz nome de cenario de preco BPS."""
    lang = normalizar_idioma(idioma)
    return ROTULOS_BPS_CENARIO_I18N[lang].get(cenario, cenario.replace("_", " "))


def traduzir_familia_glm(familia: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Traduz descricao resumida de familia GLM mantendo parametro tecnico."""
    lang = normalizar_idioma(idioma)
    txt = str(familia)
    if lang == "en":
        return txt.replace("Gaussiana", "Gaussian").replace("Normal Inversa", "Inverse Gaussian")
    if lang == "es":
        return txt.replace("Gaussiana", "Gaussiana").replace("Normal Inversa", "Normal Inversa")
    return txt
