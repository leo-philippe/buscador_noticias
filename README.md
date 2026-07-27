# buscar-noticia — Agregador de Notícias para o ENEM

Coleta notícias de 11 fontes brasileiras e internacionais, classifica automaticamente nos **23 temas do ENEM** usando Machine Learning (NLI zero-shot) e pondera com dados do **Google Trends Brasil**. Gera um Excel diário e exibe o **Top 5 do dia** no terminal.

---

## Como executar (uso diário)

```bash
# Ativar o ambiente virtual
.\venv\Scripts\activate        # Windows PowerShell
source venv/bin/activate       # Linux/macOS

# Rodar
py buscar_noticias.py
```

**Tempo médio:** ~30–60 segundos (GPU NVIDIA) · ~10 minutos (CPU)

**Saídas:**
- `noticias/noticias_YYYY-MM-DD.xlsx` — Excel com abas **Relevantes** e **Todas**
- Top 5 exibido no terminal com score ML, Trends e Score Final

---

## Instalação (primeira vez)

### Requisitos
- Python 3.10+
- NVIDIA GPU com CUDA 12.x (opcional, mas recomendado — 50× mais rápido)
- ~500 MB de espaço (modelo NLI baixado automaticamente na 1ª execução)

### Passos

```bash
# 1. Criar ambiente virtual
py -m venv venv

# 2. Ativar
.\venv\Scripts\activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Para GPU NVIDIA (CUDA 12.x) — substitui o torch da CPU:
pip install torch --index-url https://download.pytorch.org/whl/cu121

# 5. Rodar
py buscar_noticias.py
```

Na primeira execução o modelo NLI (~278 MB) é baixado automaticamente do HuggingFace.

---

## Arquitetura — Fluxo das 8 fases

```
Fase 1: Google Trends (antes da coleta)
   Consulta os 23 temas no Google Trends Brasil
   Cache diário em noticias/trends_cache.json
   Se o Google bloquear (429), ranking só por ML nesse dia

Fase 2: Coleta
   RSS (11 fontes) + The Guardian API + Nexo Jornal sitemap
   → ~200–300 artigos brutos

Fase 3: Blocklist
   Rejeita esportes, entretenimento e mercado financeiro via keywords
   Todos os demais seguem para o NLI (sem filtro por tema nesta etapa)
   → ~150–220 artigos

Fase 4: Classificação ML 2 estágios (NLI zero-shot)
   Modelo: MoritzLaurer/mDeBERTa-v3-base-mnli-xnli (~278 MB, GPU ou CPU)
   Estágio 1 — argmax sobre 23 temas, threshold 0.30
   Estágio 2 — validação binária por artigo:
     · Camada A: keyword sanity check (pelo menos 1 keyword do tema no texto)
     · Camada B: NLI binário com label mais específico, threshold 0.62
   → Cada artigo recebe: tema_enem + score_ml (0–100%)

Fase 4.5: Enriquecimento de fallbacks
   Pega os 10 melhores "Fora do Escopo" por score_ml
   Busca o conteúdo completo de cada URL (~1200 chars)
   Re-classifica com o texto enriquecido pelo mesmo pipeline 2-estágios
   → Artigos que ganham tema saem do fallback

Fase 5: Aplica scores de Trends
   Score Final = ML × 0.6 + Trends × 0.4
   Se Trends indisponível: Score Final = ML (peso total)

Fase 6: Excel
   Gera noticias/noticias_YYYY-MM-DD.xlsx com abas Relevantes + Todas

Fase 7: Top 5 no terminal
   Exibe os 5 melhores por Score Final
   Se < 5 artigos ENEM, preenche com os melhores "Fora do Escopo" (⚠)
```

---

## Estrutura de arquivos

```
buscar-noticia/
├── buscar_noticias.py          # Ponto de entrada — orquestra as 8 fases
├── config.py                   # TODAS as configurações (edite aqui)
├── requirements.txt
│
├── collectors/
│   ├── rss_collector.py        # Coleta RSS das 11 fontes
│   ├── guardian_api.py         # The Guardian API (chave gratuita "test")
│   ├── nexo_sitemap.py         # Nexo Jornal via sitemap XML
│   └── article_fetcher.py      # Busca conteúdo completo de URLs (Fase 4.5)
│
├── classifiers/
│   ├── keyword_filter.py       # Pré-filtro: blocklist
│   └── nli_classifier.py       # Classificação NLI 2-estágios (GPU/CPU)
│
├── trending/
│   └── google_trends.py        # Score de tendência + cache diário
│
├── output/
│   ├── excel_generator.py      # Gera o Excel com formatação
│   └── chat_display.py         # Exibe Top 5 no terminal (rich)
│
└── noticias/                   # Gerado automaticamente
    ├── noticias_YYYY-MM-DD.xlsx
    └── trends_cache.json
```

---

## Como atualizar — guia para IA ou desenvolvedor

### Adicionar uma nova fonte RSS

Em `config.py`, adicione uma entrada no dicionário `RSS_FEEDS`:

```python
RSS_FEEDS = {
    ...
    "Nova Fonte": "https://www.novafonte.com.br/feed/",
}
```

Se a fonte for em inglês, adicione também em `ENGLISH_SOURCES`:

```python
ENGLISH_SOURCES = {"BBC News", "Al Jazeera", "The Guardian", "Nova Fonte"}
```

Se a fonte publicar artigos com mais de 48h de defasagem, adicione em `MAX_AGE_PER_SOURCE`:

```python
MAX_AGE_PER_SOURCE = {
    "Politize!": 96,
    "Nova Fonte": 72,  # horas
}
```

### Adicionar um novo tema ENEM

Em `config.py`, adicione em **três lugares**:

1. `TEMAS_ENEM` — lista de keywords para o pré-filtro:
```python
"Novo Tema": ["palavra1", "palavra2", "frase específica"],
```

2. `TEMA_NLI_LABELS` — descrição enviada ao modelo NLI (quanto mais específica, menos falsos positivos):
```python
"Novo Tema": "descrição detalhada do tema para o modelo de IA classificar",
```

3. `TEMA_TRENDS_QUERY` — termo de busca no Google Trends:
```python
"Novo Tema": "termo de busca",
```

### Ajustar a sensibilidade da classificação

Em `config.py`:

```python
NLI_THRESHOLD = 0.38  # Aumentar → menos artigos, mais precisos
                       # Diminuir → mais artigos, mais falsos positivos
```

Recomendado entre 0.35 e 0.45.

### Adicionar palavras à blocklist

Para bloquear artigos de determinado assunto antes da classificação ML:

```python
KEYWORDS_BLOCKLIST = [
    ...
    "nova palavra a bloquear",
]

# Para fontes em inglês:
ENGLISH_BLOCKLIST = [
    ...
    "new word to block",
]
```

### Alterar o número de artigos no Top

```python
TOP_N = 5  # Altere para qualquer número
```

### Alterar o peso ML vs Trends no Score Final

```python
ML_WEIGHT = 0.6      # Peso da classificação ML
TRENDS_WEIGHT = 0.4  # Peso do Google Trends
# Soma deve ser 1.0
```

---

## Fontes ativas

| Fonte | Idioma | Artigos/dia |
|-------|--------|-------------|
| Agência Brasil | PT | ~10 |
| G1 (Globo) | PT | ~30 |
| UOL | PT | ~5–10 |
| BBC Brasil | PT | ~18 |
| BBC News | EN | ~26 |
| Al Jazeera | EN | ~25 |
| El País Brasil | PT | variável* |
| Brasil de Fato | PT | ~30 |
| Politize! | PT | ~2 (semanal) |
| Folha de S.Paulo | PT | ~30 |
| Estadão | PT | ~30 |
| The Guardian | EN | ~30 |

*El País frequentemente serve artigos antigos no RSS — o sistema detecta e descarta automaticamente.

---

## Temas ENEM cobertos (23 temas)

1. Meio Ambiente / Clima
2. Tecnologia e Sociedade
3. Fake News / Desinformação
4. Privacidade de Dados
5. Exclusão Digital
6. Saúde Mental
7. Saúde Pública / SUS
8. Alimentação
9. Desigualdade Social
10. Questão Racial
11. Direitos das Mulheres
12. Povos Indígenas
13. População LGBTQIA+
14. Pessoas com Deficiência
15. Idosos
16. Educação
17. Trabalho / Economia
18. Democracia / Cidadania
19. Mobilidade Urbana / Moradia
20. Migração / Refugiados
21. Violência / Segurança Pública
22. Direitos da Criança e do Adolescente
23. Cultura e Identidade Brasileira

---

## Entendendo os scores

| Score | Significado |
|-------|-------------|
| **Score ML (%)** | Confiança do modelo NLI de que o artigo pertence ao tema detectado. ≥ 60% = alta confiança |
| **Trends (0–100)** | Interesse do público brasileiro no Google nos últimos 7 dias. 100 = pico de popularidade |
| **Score Final** | `(ML × 0.6 + Trends × 0.4)`. Combina relevância temática com popularidade atual |

Artigos marcados com `⚠ Tema não identificado` não passaram o threshold NLI mas são os melhores disponíveis do dia.

---

## Problemas comuns

**"Google Trends retornou erro 429"**
> Limite de requisições atingido. O cache do dia será usado se já existir. Espere 24h — o sistema tentará novamente amanhã.

**"Nexo Jornal: sitemap indisponível"**
> O sitemap do Nexo está fora do ar com frequência. Ignorar — as demais fontes compensam.

**"El País: 0 artigos | 30 antigos"**
> Normal. O RSS do El País frequentemente serve artigos de meses atrás. O sistema detecta e descarta automaticamente.

**Poucos artigos em dias de domingo/feriado**
> Redações publicam menos nos fins de semana. É esperado ter 3–5 artigos nesses dias; em dias úteis chegam a 8–15.

**GPU não detectada / classificação muito lenta**
> Verifique se o torch com CUDA está instalado: `py -c "import torch; print(torch.cuda.is_available())"`. Se retornar `False`, reinstale com `pip install torch --index-url https://download.pytorch.org/whl/cu121`.
