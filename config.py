from typing import Dict, List

TEMAS_ENEM: Dict[str, List[str]] = {
    "Meio Ambiente / Clima": [
        "clima", "aquecimento global", "desmatamento", "queimada", "amazônia", "carbono",
        "biodiversidade", "seca", "enchente", "sustentabilidade", "energia renovável",
        "cop", "ipcc", "emissão", "poluição", "lixo", "reciclagem", "reflorestamento",
        "derretimento", "extinção", "floresta", "inundação", "estiagem", "solar",
        "eólica", "bioma", "cerrado", "pantanal", "mudança climática", "aquífero",
    ],
    "Tecnologia e Sociedade": [
        "inteligência artificial", "ia", "tecnologia", "digital", "internet",
        "redes sociais", "algoritmo", "automação", "robô", "metaverso",
        "cibersegurança", "hack", "dados", "startup", "inovação", "5g", "chatgpt",
        "deepfake", "computação", "software", "plataforma",
        "machine learning", "deep learning", "llm", "gemini", "openai",
    ],
    "Fake News / Desinformação": [
        "fake news", "desinformação", "mentira", "boato", "checagem", "fact-check",
        "verificação", "falso", "manipulação", "propaganda", "desinformar",
        "conspiração", "teoria conspirativa", "bot", "perfil falso", "infodemics",
    ],
    "Privacidade de Dados": [
        "privacidade", "dados pessoais", "lgpd", "vazamento", "monitoramento",
        "vigilância", "cookie", "rastreamento", "reconhecimento facial",
        "big data", "anpd", "proteção de dados",
    ],
    "Exclusão Digital": [
        "exclusão digital", "inclusão digital", "letramento digital",
        "analfabetismo digital", "brecha digital", "conectividade",
        "acesso à internet", "internet rural", "desigualdade digital",
    ],
    "Saúde Mental": [
        "saúde mental", "depressão", "ansiedade", "suicídio", "burnout",
        "estresse", "transtorno mental", "bem-estar mental", "solidão",
        "isolamento", "psicólogo", "psicoterapia", "caps", "sofrimento psíquico",
        "saúde psicológica",
    ],
    "Saúde Pública / SUS": [
        "sus", "saúde pública", "vacina", "vacinação", "epidemia", "pandemia",
        "dengue", "hospital público", "ubs", "agente comunitário",
        "medicamento", "doença infecciosa", "sarampo", "tuberculose",
        "hiv", "aids", "zika", "chikungunya", "malária", "cobertura vacinal",
        "sistema de saúde", "atenção básica", "leito hospitalar",
        "pediatra", "médico", "enfermeiro", "plantão", "internação",
        "pronto-socorro", "pronto atendimento", "cirurgia", "diagnóstico",
        "influenza", "gripe", "doença", "tratamento médico", "saúde da família",
    ],
    "Alimentação": [
        "fome", "desnutrição", "segurança alimentar", "insegurança alimentar",
        "alimentação saudável", "agrotóxico", "orgânico", "ultraprocessado",
        "obesidade", "banco de alimentos", "hipertensão", "diabetes alimentação",
        "fast food", "soberania alimentar",
    ],
    "Desigualdade Social": [
        "desigualdade", "pobreza", "extrema pobreza", "gini", "distribuição de renda",
        "classe social", "periferia", "favela", "bolsa família", "auxílio",
        "mobilidade social", "meritocracia", "vulnerabilidade social",
    ],
    "Questão Racial": [
        "racismo", "racial", "negro", "negra", "quilombola", "quilombo",
        "cotas raciais", "ação afirmativa", "discriminação racial", "preconceito racial",
        "violência racial", "genocídio negro", "movimento negro", "consciência negra",
        "desigualdade racial", "antirracismo",
    ],
    "Direitos das Mulheres": [
        "mulher", "feminismo", "feminicídio", "violência doméstica", "machismo",
        "assédio sexual", "desigualdade de gênero", "aborto", "lei maria da penha",
        "brecha salarial", "licença maternidade", "violência contra a mulher",
        "empoderamento feminino",
    ],
    "Povos Indígenas": [
        "indígena", "terra indígena", "funai", "demarcação",
        "povo originário", "yanomami", "guarani", "kaiapó",
        "cultura indígena", "proteção indígena", "aldeia",
    ],
    "População LGBTQIA+": [
        "lgbtqia", "lgbt", "gay", "lésbica", "trans", "transgênero",
        "homossexual", "homofobia", "transfobia", "identidade de gênero",
        "casamento igualitário", "direitos lgbt", "parada lgbtqia",
        "orgulho", "parada do orgulho", "diversidade sexual",
    ],
    "Pessoas com Deficiência": [
        "deficiência", "pessoa com deficiência", "pcd", "acessibilidade",
        "autismo", "cadeirante", "surdo", "cego", "braile",
        "libras", "inclusão escolar", "neurodivergente", "inclusão pcd",
    ],
    "Idosos": [
        "idoso", "idosa", "terceira idade", "envelhecimento da população",
        "aposentadoria", "alzheimer", "demência", "asilo", "ilpi",
        "estatuto do idoso", "pensão por invalidez", "previdência social idoso",
        "violência contra idoso", "direito dos idosos", "população idosa",
    ],
    "Educação": [
        "educação", "escola", "ensino", "enem", "vestibular", "faculdade",
        "analfabetismo", "evasão escolar", "educação básica",
        "professor", "mec", "bncc", "aprendizagem", "letramento",
        "pisa", "ideb", "bolsa de estudos", "prouni", "fies",
    ],
    "Trabalho / Economia": [
        "desemprego", "salário mínimo", "reforma trabalhista", "uberização",
        "pejotização", "informalidade", "clt", "sindicato", "greve",
        "trabalho escravo", "inflação", "crise econômica", "renda per capita",
        "precarização", "terceirização", "direitos trabalhistas",
    ],
    "Democracia / Cidadania": [
        "democracia", "eleição", "voto", "golpe", "autoritarismo",
        "congresso", "senado", "câmara", "stf", "constituição",
        "corrupção", "transparência", "cidadania", "liberdade de expressão",
        "direitos humanos", "estado de direito", "participação política",
    ],
    "Mobilidade Urbana / Moradia": [
        "mobilidade urbana", "transporte público", "moradia", "habitação",
        "minha casa minha vida", "sem-teto", "despejo", "metrô",
        "ônibus", "ciclovia", "congestionamento", "gentrificação",
        "especulação imobiliária", "aluguel", "reforma urbana",
    ],
    "Migração / Refugiados": [
        "migração", "migrante", "refugiado", "imigrante", "fronteira",
        "deportação", "asilo político", "venezuelano", "haitiano",
        "acnur", "crise humanitária", "xenofobia", "diáspora",
    ],
    # --- Novos temas ---
    "Violência / Segurança Pública": [
        "segurança pública", "violência urbana", "homicídio", "criminalidade",
        "sistema prisional", "encarceramento", "penitenciária", "presídio",
        "tráfico de drogas", "milícia", "desarmamento", "armas de fogo",
        "violência policial", "abordagem policial", "feminicídio violência",
        "chacina", "massacre", "crime organizado",
        "violência sexual", "tiroteio", "baleado", "atirador", "mortos",
        "ataque armado", "morte violenta",
    ],
    "Direitos da Criança e do Adolescente": [
        "trabalho infantil", "abuso infantil", "exploração de criança",
        "eca", "estatuto da criança", "proteção à criança", "conselho tutelar",
        "gravidez na adolescência", "adoção", "menor infrator", "ato infracional",
        "criança em situação de risco", "violência contra criança",
        "evasão escolar adolescente", "abuso sexual infantil",
    ],
    "Cultura e Identidade Brasileira": [
        "cultura brasileira", "identidade cultural", "patrimônio histórico",
        "patrimônio cultural", "cultura afro-brasileira", "folclore",
        "diversidade cultural", "sincretismo", "capoeira", "literatura brasileira",
        "arte brasileira", "regionalismo", "memória histórica", "museu",
        "língua portuguesa", "manifestação cultural", "tradição popular",
        "patrimônio", "religioso", "religiosidade", "santo", "arte",
        "identidade brasileira", "tradição cultural",
    ],
}

RSS_FEEDS: Dict[str, str] = {
    "Agência Brasil":   "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml",
    "G1":               "https://g1.globo.com/rss/g1/",
    "UOL":              "https://rss.uol.com.br/feed/noticias.xml",
    "BBC Brasil":       "https://feeds.bbci.co.uk/portuguese/rss.xml",
    "BBC News":         "https://feeds.bbci.co.uk/news/rss.xml",
    "Al Jazeera":       "https://www.aljazeera.com/xml/rss/all.xml",
    "El País":          "https://feeds.elpais.com/mrss-s/pages/ep/site/brasil.elpais.com/portada",
    "Brasil de Fato":   "https://brasildefato.com.br/feed",
    "Politize!":        "https://www.politize.com.br/feed/",
    "Folha de S.Paulo": "https://feeds.folha.uol.com.br/emcimadahora/rss091.xml",
    "Estadão":          "https://www.estadao.com.br/arc/outboundfeeds/rss/?outputType=xml",
    # The Guardian é coletado via API (collectors/guardian_api.py) — não duplicar aqui
}

# Sources that publish in English — bypass PT keyword check, use English blocklist instead
ENGLISH_SOURCES = {"BBC News", "Al Jazeera", "The Guardian"}

# Sources with less frequent publishing — use extended age window (hours)
MAX_AGE_PER_SOURCE: Dict[str, int] = {
    "Politize!": 96,  # Publica artigos educativos semanais/quinzenais
}

GUARDIAN_API_KEY = "test"  # Free dev key — register at open-platform.theguardian.com for production

# NLI model — multilingual, ~278MB, no API needed
NLI_MODEL = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
NLI_THRESHOLD = 0.30            # Estágio 1: threshold do argmax sobre os 23 temas
NLI_VALIDATION_THRESHOLD = 0.62 # Estágio 2: threshold da validação binária (mais exigente)

TRENDS_GEO = "BR"
TRENDS_TIMEFRAME = "now 7-d"

TEMA_TRENDS_QUERY: Dict[str, str] = {
    "Meio Ambiente / Clima":                "mudanças climáticas",
    "Tecnologia e Sociedade":               "inteligência artificial",
    "Fake News / Desinformação":            "fake news",
    "Privacidade de Dados":                 "privacidade de dados",
    "Exclusão Digital":                     "exclusão digital",
    "Saúde Mental":                         "saúde mental",
    "Saúde Pública / SUS":                  "sistema único de saúde",
    "Alimentação":                          "insegurança alimentar",
    "Desigualdade Social":                  "desigualdade social",
    "Questão Racial":                       "racismo",
    "Direitos das Mulheres":                "violência doméstica",
    "Povos Indígenas":                      "demarcação indígena",
    "População LGBTQIA+":                   "lgbtqia",
    "Pessoas com Deficiência":              "acessibilidade",
    "Idosos":                               "envelhecimento população",
    "Educação":                             "educação pública",
    "Trabalho / Economia":                  "desemprego",
    "Democracia / Cidadania":               "democracia",
    "Mobilidade Urbana / Moradia":          "moradia social",
    "Migração / Refugiados":                "refugiados brasil",
    "Violência / Segurança Pública":        "segurança pública",
    "Direitos da Criança e do Adolescente": "trabalho infantil",
    "Cultura e Identidade Brasileira":      "cultura brasileira",
}

# Labels descritivos enviados ao NLI — mais específico = menos falsos positivos
TEMA_NLI_LABELS: Dict[str, str] = {
    "Meio Ambiente / Clima":                "proteção ambiental, aquecimento global, desmatamento e sustentabilidade no Brasil",
    "Tecnologia e Sociedade":               "impacto social da inteligência artificial e tecnologia digital na sociedade",
    "Fake News / Desinformação":            "desinformação, fake news, manipulação de informação e checagem de fatos",
    "Privacidade de Dados":                 "proteção de dados pessoais, LGPD e vigilância digital",
    "Exclusão Digital":                     "falta de acesso à internet, inclusão digital e brecha tecnológica",
    "Saúde Mental":                         "saúde mental, depressão, ansiedade, suicídio e bem-estar psicológico",
    "Saúde Pública / SUS":                  "saúde pública brasileira, SUS, vacinação, epidemia e acesso a medicamentos",
    "Alimentação":                          "fome, insegurança alimentar, obesidade e alimentação saudável no Brasil",
    "Desigualdade Social":                  "desigualdade social, pobreza extrema e distribuição de renda no Brasil",
    "Questão Racial":                       "racismo, discriminação racial, violência contra negros e cotas raciais no Brasil",
    "Direitos das Mulheres":                "violência doméstica, feminicídio, machismo e direitos das mulheres",
    "Povos Indígenas":                      "direitos dos povos indígenas e demarcação de terras indígenas no Brasil",
    "População LGBTQIA+":                   "homofobia, transfobia, discriminação e violência contra pessoas LGBTQIA+",
    "Pessoas com Deficiência":              "acessibilidade e inclusão de pessoas com deficiência física, sensorial ou motora",
    "Idosos":                               "violência e direitos dos idosos, envelhecimento da população e previdência social",
    "Educação":                             "educação pública brasileira, analfabetismo, evasão escolar e professores",
    "Trabalho / Economia":                  "desemprego, precarização do trabalho, trabalho escravo e direitos trabalhistas",
    "Democracia / Cidadania":               "democracia, candidatura presidencial, eleições, golpe, autoritarismo, partidos políticos e direitos do cidadão",
    "Mobilidade Urbana / Moradia":          "transporte público, moradia popular, habitação e urbanismo social",
    "Migração / Refugiados":                "refugiados, imigrantes, xenofobia e crise humanitária no Brasil",
    "Violência / Segurança Pública":        "violência urbana, segurança pública, sistema prisional e crime organizado no Brasil",
    "Direitos da Criança e do Adolescente": "trabalho infantil, abuso e exploração de crianças, ECA e proteção da infância",
    "Cultura e Identidade Brasileira":      "patrimônio histórico, arte brasileira, folclore, tradições culturais e diversidade cultural do Brasil",
}

# Labels mais específicos para validação no Estágio 2 — mais discriminativos que TEMA_NLI_LABELS
# Objetivo: exigir menção explícita ao conceito central do tema
TEMA_VALIDATION_LABELS: Dict[str, str] = {
    "Meio Ambiente / Clima":                "aquecimento global, desmatamento, queimadas, poluição ou crise climática",
    "Tecnologia e Sociedade":               "inteligência artificial, automação, redes sociais ou impacto da tecnologia na vida das pessoas",
    "Fake News / Desinformação":            "notícias falsas, desinformação, checagem de fatos ou manipulação de informação",
    "Privacidade de Dados":                 "dados pessoais, LGPD, vazamento de dados ou vigilância digital",
    "Exclusão Digital":                     "falta de acesso à internet, inclusão digital ou desigualdade tecnológica",
    "Saúde Mental":                         "saúde mental, depressão, ansiedade, suicídio ou sofrimento psicológico",
    "Saúde Pública / SUS":                  "saúde pública, SUS, vacinação, epidemia ou acesso a serviços de saúde",
    "Alimentação":                          "fome, insegurança alimentar, desnutrição ou alimentação saudável",
    "Desigualdade Social":                  "desigualdade social, pobreza, distribuição de renda ou exclusão social no Brasil",
    "Questão Racial":                       "racismo, discriminação racial, violência contra negros ou desigualdade racial no Brasil",
    "Direitos das Mulheres":                "violência contra a mulher, feminicídio, machismo ou direitos femininos",
    "Povos Indígenas":                      "povos indígenas, demarcação de terras, Funai ou direitos de comunidades originárias",
    "População LGBTQIA+":                   "homofobia, transfobia, discriminação ou violência contra pessoas LGBT",
    "Pessoas com Deficiência":              "deficiência física, sensorial ou motora, cadeirante, acessibilidade e inclusão de PcD",
    "Idosos":                               "idosos, terceira idade, envelhecimento da população ou violência contra idosos",
    "Educação":                             "educação pública, ensino, escola, evasão escolar ou analfabetismo no Brasil",
    "Trabalho / Economia":                  "desemprego, precarização do trabalho, direitos trabalhistas ou informalidade",
    "Democracia / Cidadania":               "democracia, eleições, direitos políticos, golpe ou autoritarismo",
    "Mobilidade Urbana / Moradia":          "transporte público, moradia popular, habitação social ou urbanismo",
    "Migração / Refugiados":                "refugiados, imigração, xenofobia ou fluxo de migrantes",
    "Violência / Segurança Pública":        "violência urbana, crime, segurança pública, homicídio ou sistema prisional",
    "Direitos da Criança e do Adolescente": "criança, adolescente, trabalho infantil, abuso de menores ou ECA",
    "Cultura e Identidade Brasileira":      "arte brasileira, folclore, patrimônio cultural, tradição popular ou identidade cultural",
}

ML_WEIGHT = 0.6
TRENDS_WEIGHT = 0.4

TOP_N = 5
MAX_ARTICLES_PER_FEED = 30
MAX_AGE_HOURS = 48  # Janela padrão; sobrescrita por MAX_AGE_PER_SOURCE quando definido

KEYWORDS_BLOCKLIST = [
    # Esportes
    "futebol", "gol", "campeonato", "esporte", "atleta", "partida",
    "copa do mundo", "brasileirão", "libertadores", "champions league",
    "fórmula 1", "moto gp", "olimpíada esporte",
    # Entretenimento
    "celebridade", "fofoca", "entretenimento", "cantor", "cantora",
    "filme", "série", "netflix", "novela", "bbb", "big brother",
    "marvel", "super-herói", "super-heroína", "pantera negra", "vingadores",
    "cinema", "bilheteria", "premiação", "reality show",
    # Mercado financeiro (fora do escopo ENEM)
    "bolsa de valores", "ibovespa", "bitcoin", "criptomoeda", "nft",
    "dividendo", "ação on", "cdi", "selic taxa", "fundos imobiliários",
    "tesouro direto", "renda fixa", "taxa de juros", "poupança",
    "mercado financeiro", "ações ordinárias", "cotação", "câmbio",
]

# Blocklist para fontes em inglês (keywords ENEM estão em PT)
ENGLISH_BLOCKLIST = [
    # Sports
    "football", "soccer", "premier league", "nfl", "nba", "cricket",
    "tennis", "formula 1", "motogp", "world cup",
    # Entertainment
    "celebrity", "gossip", "movie", "film", "singer", "actor",
    "box office", "grammy", "oscar",
    # Finance/markets
    "stock market", "nasdaq", "dow jones", "s&p 500", "cryptocurrency",
    "bitcoin", "ethereum", "interest rate hike", "hedge fund",
]
