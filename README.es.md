[English](README.md) | [Português (BR)](README.pt-BR.md) | **Español**

# Study-a-thon 2026 (Equipo 03 Coração Gaudério)

**El Punto Ciego del Presupuesto Cardíaco en el SUS: ¿Estamos Siguiendo a los Pacientes Correctos?**

Repositorio oficial con el código fuente, análisis estadísticos y econométricos, figuras científicas, póster A0, artículo científico completo y tablero interactivo desarrollados por el **Equipo 03 Coração Gaudério** para la 1ª edición del **Study-a-thon 2026**.

**Tablero interactivo en línea (en portugués por defecto, con selector integrado a inglés y español):** https://studyathon-2026-coracao-gauderio.streamlit.app/

**Equipo:**
- Lucas Leonardo Ciaramella Reis (Economista, Análisis de Datos y Farmacoeconomía)
- Ulisses Ricalde Dornelles da Silva (Educador Físico y Salud Colectiva)
- Tales Ricalde Dornelles da Silva (Ideación y Producto)

---

## 1. Contexto, Hipótesis y Pregunta PECOT

Bajo las restricciones presupuestarias impuestas por el Techo de Gastos (Enmienda Constitucional nº 95/2016) y el Nuevo Marco Fiscal (Ley Complementaria nº 200/2023), la gestión del Sistema Único de Salud (SUS) de Brasil necesita ir más allá de listas estáticas de los pacientes más costosos del momento ("foto actual" del Top 5%).

Investigamos una cohorte longitudinal de **460.627 adultos** (18 a 100 años) acompañados entre 2022 y 2025 en la base **Nexus Cardiometabólico**, cubriendo los 14 grupos CIE-10 del desafío cardiovascular y cardiometabólico, con ventana basal de 2022 a 2023 y ventana prospectiva de desenlace de 2024 a 2025 (excluyendo 6.348 fallecimientos en la línea de base para prevenir sesgo de tiempo inmortal y fuga temporal).

**Hipótesis evaluadas:**
- **H1 (Transitoriedad y nuevos ingresantes):** El grupo de altísimo costo (Top 5%) sufre una fuerte regresión a la media entre bienios, de modo que la mayor parte del gasto cardiovascular futuro proviene de nuevos ingresantes incidentes, y no de los superutilizadores históricos persistentes.
- **H2 (Señal preventiva ambulatoria):** El acceso previo a terapias cardioprotectoras en el Componente Especializado de la Asistencia Farmacéutica (CEAF, farmacia de alto costo del SUS) y el seguimiento cardiológico ambulatorio se asocian con menor riesgo de transición crítica y menor mortalidad intrahospitalaria dentro de los subgrupos homogéneos de Enfermedad Isquémica del Corazón (`I20-I25`) e Insuficiencia Cardíaca (`I50`).

**Estructura PECOT:**
- **P (Población):** Adultos con enfermedades cardiovasculares y cardiometabólicas en la cohorte longitudinal Nexus (2022 a 2025, `n = 460.627`).
- **E (Exposición):** Uso basal (2022 a 2023) de medicamentos cardioprotectores en el CEAF, uso frecuente de Unidad de Pronto Atendimento (UPA, 3 o más visitas) y consulta previa con cardiólogo.
- **C (Comparación):** Pacientes sin exposición previa al CEAF o con distintos niveles de seguimiento ambulatorio, comparados dentro de la misma indicación y equilibrados mediante *Overlap Weights* (ATO).
- **O (Desenlace):** Ingreso o permanencia en el Top 5% de gasto cardiovascular (`I00-I99`), gasto total (SIH y SIA), uso de UCI y muerte intrahospitalaria cardiovascular.
- **T (Tiempo):** Línea de base en 2022 a 2023 y ventana prospectiva de desenlace en 2024 a 2025.

---

## 2. Principales Hallazgos

- **Concentración del gasto (`I00-I99`, 2024 a 2025):** El gasto cardiovascular estricto sumó **R$ 921,90 millones** (`82,18%` en hospitalizaciones en el SIH deduplicado por `atendimento_id` y `17,82%` ambulatorio en el SIA), con `43,72%` de ceros y mediana de R$ 22,00. El Top 5% concentró el **64,58%** del gasto total.
- **Regresión a la media del 92,83% (H1 confirmada):** Solo el **7,17%** (`1.652` de `23.032`) de los superutilizadores de 2022 a 2023 permaneció en el Top 5% en 2024 a 2025. El principal motor fiscal fueron los **21.380 nuevos ingresantes incidentes** (`Incidente_Novo_Top5`), que consumieron **R$ 550,40 millones (`59,70%` del gasto total)**, con `79,83%` de ingreso en UCI, `9,72%` de mortalidad intrahospitalaria CV y apenas `9,30%` de acceso previo al CEAF (frente al `18,84%` en el grupo estable).
- **Estratificación de riesgo:** La regresión logística con validación fuera de muestra (`70/30`, `n = 437.595`) alcanzó `AUC-ROC = 0,7059` y Puntaje de Brier de `0,0453`, con señal protectora del CEAF basal (`OR = 0,5144`, `-2,46` puntos porcentuales).
- **Econometría Two-Part y Farmacoeconomía (H2):** El modelo en dos partes validado por la Prueba de Park Modificada (`lambda = 1,8449`, familia Gamma con enlace Log) y la Prueba de Pregibon (`p = 2,09e-8`) mostró que la consulta previa con cardiólogo se asocia con una reducción del `21,9%` en la intensidad condicional del gasto positivo (`exp(beta) = 0,7813`). Con *Overlap Weights* (`max SMD = 0,0000`), en `I20-I25` (`n = 93.580`) el Clopidogrel se asoció con `OR = 0,2259` para ingreso al Top 5%, `OR = 0,3985` para muerte CV y ahorro de `-R$ 1.974,16`; en `I50` (`n = 53.416`), Sacubitril/Valsartán se asoció con `OR = 0,7968` para Top 5%, `OR = 0,8256` para muerte CV y reducción del `26,1%` en el gasto hospitalario bruto (SIH).
- **Impacto presupuestario en el SUS:** Reducciones del `5%`, `10%` y `20%` en el ingreso incidente proyectan ahorros netos bienales de **R$ 26,73 millones**, **R$ 53,47 millones** y **R$ 106,93 millones** (`R$ 25.008,09` ahorrados por caso incidente evitado). En `I20-I25`, el punto de equilibrio financiero para búsqueda activa de usuarios recurrentes de UPA sin CEAF alcanza **R$ 54,03/paciente/mes** en 12 meses.
- **Proporcionalidad por estado (UF) y robustez estatal:** São Paulo lidera el gasto bruto (`R$ 310,14 millones`, `40,21%` de la muestra), pero ocupa el puesto 19 en gasto promedio por paciente (`R$ 1.674,54`), respaldado por la mayor cobertura basal de CEAF (`29,61%`), mientras que estados con mayor gasto proporcional presentan baja cobertura preventiva y alta dependencia hospitalaria (`SC`: `R$ 3.183,01/paciente`, `5,66%` CEAF vs. `CE`: `R$ 1.078,03/paciente`, `25,44%` CEAF en muestras de ~14,5 mil pacientes). Una mayor cobertura de CEAF se correlacionó con menor mortalidad CV entre los 27 estados (`Spearman rho = -0,3938`, `p = 0,0421`), y la asociación protectora individual del CEAF se mantuvo consistente tras ajustar por efectos fijos de los 27 estados (`OR = 0,5546`, `p < 0,0001`).

---

## 3. Entregables y Estructura del Repositorio

```text
studyathon_2026/
├── README.md                                        # Visión general del proyecto (inglés, predeterminado en GitHub)
├── README.pt-BR.md                                  # Visión general del proyecto (portugués de Brasil)
├── README.es.md                                     # Visión general del proyecto (español)
├── requirements.txt
├── .gitignore
├── dados/
│   └── deploy/                                      # Cubos agregados anónimos (< 2 MB) y metadatos del tablero
│       ├── cubo_superutilizadores.parquet
│       ├── curva_anual_persistencia.parquet
│       ├── dicionario_variaveis.json
│       ├── pareto_distribuicao.parquet
│       ├── quantis_superutilizadores.parquet
│       └── resultados_estatisticos.json
├── docs/
│   ├── entrega_a_evidencia_picot.pdf                # Entregable A: Artículo científico completo en PDF
│   └── entrega_a_evidencia_picot.md                 # Fuente Markdown del artículo científico
├── reports/
│   ├── figures/                                     # Figuras científicas de alta resolución (300 DPI)
│   │   ├── fig1_pareto_transicao.png
│   │   ├── fig2_forest_plot_preditores.png
│   │   ├── fig3_farmacoeconomia_subgrupos.png
│   │   └── fig4_impacto_orcamentario_sus.png
│   ├── poster/
│   │   ├── gerar_poster.py                          # Script generador del póster A0 vertical
│   │   ├── poster_studyathon_2026_time03.pdf        # Entregable A: Póster científico oficial en PDF
│   │   └── poster_studyathon_2026_time03.png        # Imagen de alta resolución del póster
│   └── slides/
│       └── apresentacao_studyathon_2026.md          # Guion de la presentación final
└── src/
    ├── ingestion/                                   # Construcción de la cohorte longitudinal y prevención de sesgos
    │   ├── auditoria_base.py
    │   └── processar_coorte.py
    ├── analytics/                                   # Modelado estadístico, econometría, BIA y exportación PDF
    │   ├── analise_picot.py
    │   ├── exportar_entrega_a_pdf.py
    │   ├── resultados_estatisticos.json
    │   └── sensibilidade_uf_proporcionalidade.py
    └── dashboard/                                   # Entregable B: Tablero interactivo Streamlit + DuckDB + Plotly
        ├── app.py
        ├── gerar_cubo.py
        ├── i18n.py
        └── queries.py
```

---

## 4. Cómo Ejecutar el Tablero Localmente (Entregable B)

El tablero interactivo inicia en portugués por defecto (con selector integrado en la barra lateral para inglés y español) y lee exclusivamente los cubos agregados anónimos en `dados/deploy/` mediante DuckDB, respondiendo a los filtros en menos de 1 segundo y sin requerir los archivos brutos originales.

1. Cree y active un entorno virtual Python (`3.11+` recomendado):
   ```bash
   python -m venv .venv
   ```
   En Windows (PowerShell):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   En Linux/macOS:
   ```bash
   source .venv/bin/activate
   ```
2. Instale las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicie el servidor Streamlit:
   ```bash
   streamlit run src/dashboard/app.py
   ```
4. Acceda en el navegador a `http://localhost:8501`.

---

## 5. Gobernanza de Datos, Privacidad y Citación Obligatoria

- **Privacidad y no redistribución de microdatos:** Ningún microdato individual ni archivo bruto o intermedio de la base Nexus (`dados/raw/` y `dados/processed/`) está versionado en este repositorio, en cumplimiento de la Ley General de Protección de Datos de Brasil (LGPD) y las reglas del desafío. Solo se incluyen código fuente, resultados estadísticos agregados, figuras y entregables oficiales.
- **Citación obligatoria de la base Nexus Cardiometabólico:**
  Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391.
