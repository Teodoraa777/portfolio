# Plan de Revision de Codigo — Personalizacion del Portafolio

## Objetivo

Revisar cada proyecto para reemplazar datos simulados, ajustar narrativas,
y personalizar el portafolio con tu experiencia real. Esto convierte el
portafolio de "generico profesional" a "inequivocamente tuyo".

---

## Fase 1: Identidad y Branding (30 min)

### 1.1 README principal (`README.md` / `README_ES.md`)

- [ ] Verificar que el link de Upwork sea correcto: `https://www.upwork.com/freelancers/~lauraprieto`
- [ ] Agregar tu foto de perfil o logo si tienes uno
- [ ] Ajustar la seccion "About Me" con tu voz real — reescribir en primera persona como te presentarias a un cliente
- [ ] Verificar que el stack tecnologico liste SOLO herramientas que realmente dominas
- [ ] Agregar LinkedIn u otras redes si quieres
- [ ] Revisar que los "Key Results" sean cifras que puedas defender en una entrevista

### 1.2 Contacto y links

- [ ] `README.md` linea 80-84: verificar Upwork URL, GitHub handle
- [ ] `LICENSE`: verificar nombre "Laura Prieto" y ano 2026
- [ ] Todos los `README.md` de cada proyecto: verificar consistencia del nombre

---

## Fase 2: Proyecto por Proyecto

### P01 — Customer Churn Prediction

**Archivos a revisar:**
- `01-customer-churn-prediction/README.md`
- `01-customer-churn-prediction/data/generate_data.py`
- `01-customer-churn-prediction/notebooks/create_notebooks.py`

**Personalizacion:**
- [ ] README: agregar contexto real — "Basado en un proyecto para [tipo de cliente]" o "Inspirado en mi experiencia con [industria]"
- [ ] Considerar si tienes datos reales anonimizados de algun proyecto de churn que puedas usar en lugar de los simulados
- [ ] Revisar las conclusiones del notebook `02_modeling.ipynb` — agregar recomendaciones de negocio que reflejen tu experiencia
- [ ] SHAP waterfall plot: agregar interpretacion en lenguaje de negocio, no solo tecnico
- [ ] Si el AUC-ROC 0.91 no coincide con tu experiencia real, ajustar `generate_data.py` (parametro `intercept` y `noise`)

**Nivel de esfuerzo:** Bajo — el proyecto esta bien calibrado

---

### P02 — Demand Forecasting

**Archivos a revisar:**
- `02-demand-forecasting/README.md`
- `02-demand-forecasting/src/models.py`
- `02-demand-forecasting/notebooks/create_notebooks.py`

**Personalizacion:**
- [ ] README: agregar contexto — "Para un retailer de [categoria] en LATAM" o similar
- [ ] Si tienes datos reales de ventas (anonimizados), reemplazar `retail_sales.csv`
- [ ] Revisar que el MAPE 6.3% sea realista para tu contexto. Si trabajas con datos mas ruidosos, ajustar a 8-12%
- [ ] Agregar estacionalidad especifica a tu industria (ej: Black Friday, Navidad, Dia de la Madre en LATAM)
- [ ] Considerar agregar un modelo adicional si usas uno especifico (Prophet, etc.)

**Nivel de esfuerzo:** Medio — puede requerir recalibrar datos

---

### P03 — Econometric Panel Analysis

**Archivos a revisar:**
- `03-econometric-panel-analysis/README.md`
- `03-econometric-panel-analysis/data/generate_data.py`
- `03-econometric-panel-analysis/notebooks/create_notebooks.py`

**Personalizacion:**
- [ ] Este proyecto es tu diferenciador clave vs otros data scientists en Upwork. Destacar tu formacion en econometria
- [ ] README: agregar referencia a tu formacion academica o experiencia con datos de panel
- [ ] Si has hecho analisis de panel real (tesis, trabajo), mencionar el contexto (sin datos confidenciales)
- [ ] Los 30 paises LATAM ya estan bien. Verificar que los nombres de paises son correctos
- [ ] Agregar interpretacion economica en las conclusiones — que significan los coeficientes para un tomador de decisiones?
- [ ] Considerar agregar test de Breusch-Pagan o test de raiz unitaria si los has usado

**Nivel de esfuerzo:** Bajo — proyecto solido, solo necesita narrativa personal

---

### P04 — E-Commerce Analytics Dashboard

**Archivos a revisar:**
- `04-ecommerce-analytics-dashboard/README.md`
- `04-ecommerce-analytics-dashboard/dashboard/app.py`
- `04-ecommerce-analytics-dashboard/src/rfm.py`
- `04-ecommerce-analytics-dashboard/notebooks/create_notebooks.py`

**Personalizacion:**
- [ ] Este proyecto debe gritar "400+ tiendas". Asegurar que el README lo destaque
- [ ] Revisar que las categorias de tiendas reflejen tus verticales reales (moda, electronica, etc.)
- [ ] Los segmentos RFM: renombrar si usas nombres diferentes en tu trabajo diario
- [ ] Dashboard (`app.py`): ajustar colores/branding a tu marca personal
- [ ] Agregar screenshots del dashboard al README (ejecutar `app.py`, capturar pantalla, guardar en `results/`)
- [ ] Si usas metricas especificas de Shopify/WooCommerce que no estan (ej: tasa de abandono de carrito), agregarlas
- [ ] Considerar agregar filtro por plataforma (Shopify vs WooCommerce) si no existe

**Nivel de esfuerzo:** Medio-Alto — el dashboard es la pieza mas visible

---

### P05 — Automated Data Pipeline

**Archivos a revisar:**
- `05-automated-data-pipeline/README.md`
- `05-automated-data-pipeline/config/pipeline_config.yaml`
- `05-automated-data-pipeline/notebooks/before_after_comparison.ipynb`

**Personalizacion:**
- [ ] README: agregar ejemplo real — "Automatice el pipeline de [tipo de datos] para [tipo de empresa]"
- [ ] El claim de "80% reduccion" necesita soporte. El notebook lo demuestra pero agregar un parrafo explicando el benchmark
- [ ] Si usas herramientas especificas (Airflow, Prefect, dbt), mencionarlas como "en produccion uso X, este proyecto demuestra los conceptos base"
- [ ] Los tipos de errores en los datos crudos (fechas mixtas, monedas, duplicados) — verificar que reflejen problemas reales que has visto
- [ ] Considerar agregar un segundo pipeline para datos de e-commerce (mas relevante a tu perfil)

**Nivel de esfuerzo:** Bajo — pipeline funcional, solo narrativa

---

### P06 — CAD Design Optimization

**Archivos a revisar:**
- `06-cad-design-optimization/README.md`
- `06-cad-design-optimization/docs/cad_workflow.md`
- `06-cad-design-optimization/src/parametric_optimizer.py`

**Personalizacion:**
- [ ] Este proyecto conecta tu perfil CAD con data science. Es UNICO — destacarlo mucho
- [ ] README: agregar fotos/renders de tus disenos reales en SolidWorks/Rhino (con permiso)
- [ ] Agregar materiales especificos que uses en tus proyectos al `MATERIALS_DB`
- [ ] Si has hecho optimizacion de costos real, ajustar los precios en `cost_estimator.py` a valores reales de tu industria
- [ ] `docs/cad_workflow.md`: ajustar el timeline a tu proceso real
- [ ] Considerar agregar imagenes de capturas de pantalla de Grasshopper/SolidWorks
- [ ] Si tienes archivos .STL o .STEP de ejemplo (no confidenciales), agregarlos en un folder `examples/`

**Nivel de esfuerzo:** Alto — el mas importante de personalizar porque es tu diferenciador

---

### P07 — Shopify/WooCommerce Store Analytics

**Archivos a revisar:**
- `07-shopify-store-analytics/README.md`
- `07-shopify-store-analytics/data/generate_data.py`
- `07-shopify-store-analytics/src/ab_testing.py`
- `07-shopify-store-analytics/src/pricing.py`

**Personalizacion:**
- [ ] Las 420 tiendas simulan tu experiencia con 400+. Verificar que las categorias (Fashion, Electronics, etc.) reflejen tus verticales reales
- [ ] Los paises (Mexico, Colombia, Argentina, etc.) ya son LATAM-focused. Ajustar pesos si tu distribucion real es diferente
- [ ] Si has hecho A/B tests reales, agregar un caso de estudio en el README con resultados reales (anonimizados)
- [ ] Precios: ajustar los rangos de precio en `generate_data.py` a tus verticales reales
- [ ] Si usas herramientas especificas (Google Optimize, Optimizely, Shopify A/B), mencionarlas
- [ ] Agregar metricas de Shopify que uses en tu dia a dia (ej: tasa de devolucion, LTV por canal)

**Nivel de esfuerzo:** Medio — datos ya son realistas, solo afinar detalles

---

### P08 — BI Dashboard Templates

**Archivos a revisar:**
- `08-bi-dashboard-templates/README.md`
- `08-bi-dashboard-templates/sql/*.sql`
- `08-bi-dashboard-templates/docs/power_bi_guide.md`

**Personalizacion:**
- [ ] Si tienes dashboards Power BI reales (con datos anonimizados), agregar screenshots
- [ ] Las queries SQL: verificar que el dialecto sea el que usas (PostgreSQL vs MySQL vs SQL Server)
- [ ] Las medidas DAX en `power_bi_guide.md`: agregar tus medidas favoritas que uses en produccion
- [ ] Si usas un esquema de datos diferente al star schema documentado, ajustar `data_model.md`
- [ ] Considerar agregar un archivo `.pbix` de ejemplo (sin datos reales)
- [ ] Agregar nombres de KPIs en espanol si tus clientes son hispanohablantes

**Nivel de esfuerzo:** Bajo — es documentacion, rapido de ajustar

---

## Fase 3: Calidad de Codigo (1-2 horas)

### 3.1 Consistencia

- [ ] Ejecutar `black --check .` y `ruff check .` en todos los proyectos
- [ ] Verificar que todos los `__init__.py` tengan docstrings consistentes
- [ ] Verificar que todos los `create_notebooks.py` funcionen sin errores
- [ ] Eliminar cualquier `__pycache__` que se haya escapado al gitignore

### 3.2 Ejecutar notebooks

- [ ] P01: `01_eda.ipynb` y `02_modeling.ipynb` — verificar que corren completos
- [ ] P02: `01_eda.ipynb` y `02_modeling.ipynb`
- [ ] P03: `01_panel_analysis.ipynb`
- [ ] P04: `01_rfm_analysis.ipynb`, `02_cohort_analysis.ipynb`, `03_clv_analysis.ipynb`
- [ ] P05: `before_after_comparison.ipynb`
- [ ] P06: `design_optimization.ipynb`
- [ ] P07: `01_ab_testing.ipynb`, `02_pricing_optimization.ipynb`, `03_inventory_management.ipynb`
- [ ] Guardar notebooks con outputs para que GitHub los renderice

### 3.3 Seguridad

- [ ] Verificar que no hay emails reales, tokens, o API keys en el codigo
- [ ] Verificar que `.gitignore` cubre `.env`, `*.key`, `credentials*`
- [ ] Verificar que los CSVs no contienen datos personales reales

---

## Fase 4: Presentacion Final (1 hora)

### 4.1 GitHub

- [ ] Crear repositorio en github.com/Teodora777/portfolio
- [ ] Agregar descripcion: "Data Science, Econometrics, CAD & E-Commerce Portfolio"
- [ ] Agregar topics: `data-science`, `python`, `machine-learning`, `econometrics`, `e-commerce`, `portfolio`
- [ ] Configurar GitHub Pages si quieres una pagina web del portafolio
- [ ] Pin the repository en tu perfil de GitHub

### 4.2 Upwork

- [ ] Agregar el link del repo en tu perfil de Upwork
- [ ] Crear un "Project" en Upwork por cada uno de los 8 proyectos con screenshots
- [ ] En tu descripcion de Upwork, referenciar las metricas: AUC-ROC 0.91, MAPE 6.3%, 80% reduccion, 400+ tiendas

### 4.3 Screenshots y demos

- [ ] Ejecutar el dashboard (P04) y capturar 2-3 screenshots
- [ ] Capturar los SHAP plots del P01
- [ ] Capturar el Pareto front del P06
- [ ] Agregar todas las imagenes en los READMEs respectivos

---

## Prioridad de Personalizacion

| Prioridad | Proyecto | Razon |
|-----------|----------|-------|
| 1 | P06 CAD Optimization | Diferenciador unico — nadie mas tiene esto |
| 2 | P04 E-Commerce Dashboard | Demuestra escala (400+ tiendas) visualmente |
| 3 | P01 Churn Prediction | Proyecto clasico, debe ser impecable |
| 4 | P07 Store Analytics | Conecta e-commerce con analytics |
| 5 | P03 Panel Analysis | Diferenciador de econometria |
| 6 | P05 Data Pipeline | Demuestra habilidad de ingenieria |
| 7 | P02 Demand Forecasting | Solido pero comun |
| 8 | P08 BI Templates | Documentacion de soporte |

---

## Tiempo Estimado Total

| Fase | Tiempo |
|------|--------|
| Fase 1: Identidad | 30 min |
| Fase 2: Personalizacion por proyecto | 4-6 horas |
| Fase 3: Calidad de codigo | 1-2 horas |
| Fase 4: Presentacion | 1 hora |
| **Total** | **7-10 horas** |

*Recomendacion: hacer Fase 1 + los 3 proyectos de mayor prioridad primero (P06, P04, P01), luego iterar.*
