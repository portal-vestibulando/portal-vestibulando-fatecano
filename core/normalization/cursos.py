import re

def normalize_curso_name(name):
    if not name:
        return ""

    # Trata textos com espaços entre letras (ex: "S O L D A G E M")
    letras_sem_espaco = name.replace(" ", "")
    if len(name) > 3 and len(letras_sem_espaco) < len(name) / 1.5:
        name = letras_sem_espaco

    name = name.strip()

    # ------------------------------------------------------------------ #
    #  CURSO_MAPPING                                                       #
    #  Apenas correções tipográficas/ortográficas e abreviações do mesmo  #
    #  nome. NÃO inclui equivalências semânticas entre cursos distintos   #
    #  — essas ficam na tabela CursoAlias no banco.                       #
    # ------------------------------------------------------------------ #
    CURSO_MAPPING = {

        # --- Textos espaçados vindos de OCR ruim ---
        "A G R O In D Ú S T R Ia": "Agroindústria",
        "A G R O N e G Ó C Io": "Agronegócio",
        "A L Im e N T O S": "Alimentos",
        "B Io C O M B U S T Ív e Is": "Biocombustíveis",
        "E S T R A D A S": "Estradas",
        "L O G Í S T I C A": "Logística",
        "M A R K e T In G": "Marketing",
        "S O L D A G e M": "Soldagem",

        # --- Erros ortográficos ---
        "Logistica": "Logística",
        "Instalações Eletricas": "Instalações Elétricas",
        "Bioenergia Sucro-Alcooleira": "Bioenergia Sucroalcooleira",

        # --- Abreviações de PDF (mesmo curso, texto cortado) ---
        "Design de Produto Com Ênfase Em Proc. de Prod. e Indust.": "Design de Produto com Ênfase em Processos de Produção e Industrialização",
        "Gestão da Sustent. Ambiental, Social e Governança Corporativa": "Gestão da Sustentabilidade Ambiental, Social e Governança Corporativa",

        # --- Agronegócio ---
        "Agronegócios": "Agronegócio",
        "Agronegócio (Agronegócios)": "Agronegócio",
        "Agronegócio (Gestão do Agronegócio)": "Agronegócio",

        # --- Análise e Desenvolvimento de Sistemas ---
        "Análise e Desenvolvimento de Sistemas (ASTI)": "Análise e Desenvolvimento de Sistemas",
        "Análise e Desenvolvimento de Sistemas (Processamento de Dados)": "Análise e Desenvolvimento de Sistemas",
        "Análise de Sistemas e Tecnologia da Informação": "Análise e Desenvolvimento de Sistemas",
        "Análise de Sistemas e Tecnologias da Informação": "Análise e Desenvolvimento de Sistemas",

        # --- Automação de Escritório e Secretariado ---
        "Automação de Escritórios e Secretariado": "Automação de Escritório e Secretariado",

        # --- Biocombustíveis ---
        "Biocombustíveis (Bioenergia)": "Biocombustíveis",
        "Bioenergia Sucroalcooleira": "Biocombustíveis",
        "Bioenergia (Bioenergia Sucroalcooleira)": "Biocombustíveis",

        # --- Construção Civil - Edifícios ---
        "Construção Civil - Modalidade Edifícios": "Construção Civil - Edifícios",
        "Construção de Edifícios": "Construção Civil - Edifícios",
        "Edifícios": "Construção Civil - Edifícios",

        # --- Construção Civil - Movimento de Terra e Pavimentação ---
        "Construção Civil - Mod. Movim. de Terra e Pavimentação": "Construção Civil - Movimento de Terra e Pavimentação",
        "Construção Civil - Modalidade Movimento de Terra e Pavimentação": "Construção Civil - Movimento de Terra e Pavimentação",
        "Construção Civil-Modalidade Movimento de Terra e Pavimentação": "Construção Civil - Movimento de Terra e Pavimentação",
        "Movimento de Terra e Pavimentação": "Construção Civil - Movimento de Terra e Pavimentação",

        # --- Construção e Manutenção de Sistemas de Navegação Fluvial ---
        "Construção e Manut. de Sist. de Naveg. Fluvial": "Construção e Manutenção de Sistemas de Navegação Fluvial",

        # --- Gestão Empresarial (sem ênfase) ---
        "Gestão Empresarial (Processos Gerenciais)": "Gestão Empresarial",

        # --- Gestão Empresarial - Ênfase em Comércio Exterior e Marketing ---
        "Gestão Empres. - Ênfase em Comex e Mkt": "Gestão Empresarial - Ênfase em Comércio Exterior e Marketing",
        "Gestão Empresarial - Ênf. em Comex e Mkt": "Gestão Empresarial - Ênfase em Comércio Exterior e Marketing",
        "Gestão Empresarial - Ênfase em Comércio Exterior e Marketing": "Gestão Empresarial - Ênfase em Comércio Exterior e Marketing",

        # --- Gestão Empresarial - Ênfase em Comércio Exterior e Sistemas de Informação ---
        "Gestão Empresarial - Ênf. em Comex e Si": "Gestão Empresarial - Ênfase em Comércio Exterior e Sistemas de Informação",
        "Gestão Empresarial-Ênfase em Comex e Sistemas de Informação": "Gestão Empresarial - Ênfase em Comércio Exterior e Sistemas de Informação",
        "Gestão Empresarial - Ênfase em Comércio Exterior e Sistemas de Informação": "Gestão Empresarial - Ênfase em Comércio Exterior e Sistemas de Informação",

        # --- Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Gestão Aeroportuária e Sistemas de Informação ---
        "Gestão Empres. - Ênfase em Comex, Mkt, Gest Aeroport. e Si": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Gestão Aeroportuária e Sistemas de Informação",
        "Gestão Empresarial-Ênf. em Comex,Mkt,Si e Log. Aerop.": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Sistemas de Informação e Logística Aeroportuária",
        "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Sistemas de Informação e Logística Aeroportuária": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Sistemas de Informação e Logística Aeroportuária",

        # --- Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Secretariado Executivo e Sistemas de Informação ---
        "Gestão Empres. - Ênfase em Comex, Mkt, Sec. Exec. e Sist. Inf.": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Secretariado Executivo e Sistemas de Informação",
        "Gestão Empresarial - Ênfases em Comércio Exterior, Marketing, Secretariado Executivo e Sistemas de Informação": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Secretariado Executivo e Sistemas de Informação",
        "Gestão Empresarial-Ênf. em Comex,Mkt,Secr. Exec. e Si": "Gestão Empresarial - Ênfase em Comércio Exterior, Marketing, Secretariado Executivo e Sistemas de Informação",

        # --- Gestão da Produção Industrial ---
        "Gestão da Produção Industrial (Calçados)": "Gestão da Produção Industrial",
        "Gestão da Produção de Calçados": "Gestão da Produção Industrial",

        # --- Informática para Negócios ---
        "Informática e Negócios": "Informática para Negócios",
        "Informática para A Gestão de Negócios": "Informática para Negócios",
        "Informática - Ênfase em Gestão de Negócios": "Informática para Negócios",

        # --- Banco de Dados (ex-Informática com ênfase em BD e Redes) ---
        "Banco de Dados Ou Redes de Computadores": "Banco de Dados",
        "Informática (Banco de Dados e Redes de Computadores)": "Banco de Dados",
        "Informática - Ênf. em Banco de Dados e Redes de Computadores": "Banco de Dados",
        "Informática - Ênfases em Banco de Dados e Redes de Computadores": "Banco de Dados",
        "Informática - Ênfases em Bco de Dados e Redes de Computadores": "Banco de Dados",
        "Informática com Ênfases em Banco de Dados e Redes de Computadores": "Banco de Dados",
        "Informática-Ênf. em Bco de Dados e Redes de Comput.": "Banco de Dados",

        # --- Gestão Financeira (ex-Informática com ênfase em Gest. Financeira) ---
        "Informática - Modalidade Gestão Financeira e Gestão da Produção Industrial": "Gestão Financeira",
        "Informática - Modalidades Gestão Financeira e Gestão da Produção Industrial": "Gestão Financeira",
        "Informática - Modalidades Gestão Financeira e da Gestão da Produção Industrial": "Gestão Financeira",
        "Informática - Gestão Financeira e Gestão da Produção Industrial": "Gestão Financeira",
        "Informática - Modalidade Gestão Financeira / Modalidade Gestão da Produção Industrial": "Gestão Financeira",
        "Informática-Mod. Gestão Finan. e Gestão da Prod. Ind.": "Gestão Financeira",
        "Informática-Mod. Gestão Financeira e Gestão da Prod. Industr.": "Gestão Financeira",

        # --- Jogos Digitais ---
        "Jogos Digitais (ASTI)": "Jogos Digitais",

        # --- Logística ---
        "Logística (Logística e Transportes)": "Logística",
        "Logística - Ênfase em Transportes": "Logística",
        "Logística - Ênfase Transportes": "Logística",
        "Logística e Transportes": "Logística",

        # --- Logística Aeroportuária ---
        "Logística (Logística Aeroportuária)": "Logística Aeroportuária",
        "Logistica (Logística Aeroportuária)": "Logística Aeroportuária",

        # --- Logística para O Agronegócio ---
        "Logística para O Agronegócio - Modalidade Mercado Internacional": "Logística para O Agronegócio",
        "Logística para O Agronegócio - Mod. Merc. Internacional(Manhã)": "Logística para O Agronegócio",

        # --- Materiais ---
        "Materiais (Poliméricos, Cerâmicos Ou Metálicos)": "Materiais",
        "Materiais - Ênfase em Materiais Poliméricos, Cerâmicos Ou Metálicos": "Materiais",
        "Materiais - Ênf. em Mat. Polim, Cerâm. Ou Metál.": "Materiais",

        # --- Materiais, Processos e Componentes Eletrônicos ---
        "Materiais, Processos e Componentes Eletrônicos (Processos Eletrônicos)": "Materiais, Processos e Componentes Eletrônicos",
        "Eletrônica: Materiais, Processos e Componentes Eletrônicos": "Materiais, Processos e Componentes Eletrônicos",

        # --- Mecatrônica Industrial ---
        "Mecatrônica Industrial (Produção)": "Mecatrônica Industrial",

        # --- Mecânica - Processos de Produção ---
        "Mecânica - Modalidade Processos de Produção": "Mecânica - Processos de Produção",
        "Mecânica - Modalidade: Processos de Produção": "Mecânica - Processos de Produção",

        # --- Projetos Mecânicos (ex-Mecânica Modalidade Projetos) ---
        "Mecânica - Modalidade Projetos": "Projetos Mecânicos",
        "Mecânica - Modalidade Projetos (Projetos Mecânicos)": "Projetos Mecânicos",
        "Mecânica - Projetos": "Projetos Mecânicos",

        # --- Soldagem (ex-Mecânica Modalidade Soldagem) ---
        "Mecânica - Modalidade Soldagem": "Soldagem",
        "Mecânica - Processos de Soldagem": "Soldagem",
        "Mecânica  - Processos de Soldagem": "Soldagem",
        "Mecânica: Processos de Soldagem": "Soldagem",

        # --- Operação e Administração de Sistemas de Navegação Fluvial ---
        "Operação e Admin. de Sist. de Naveg. Fluvial": "Operação e Administração de Sistemas de Navegação Fluvial",

        # --- Polímeros ---
        "Polímeros (Produção de Plásticos)": "Polímeros",
        "Polímeros (Produção de Materiais Plásticos)": "Polímeros",
        "Produção de Plásticos": "Polímeros",
        "Produção de Materiais Plásticos": "Polímeros",
        "Desenvolvimento de Produtos Plásticos": "Polímeros",
        "Produção - Ênfase em Plásticos": "Polímeros",

        # --- Processos Metalúrgicos ---
        "Processos Metalúrgicos (Metalurgia)": "Processos Metalúrgicos",
        "Metalurgia": "Processos Metalúrgicos",

        # --- Produção Industrial ---
        "Produção": "Produção Industrial",
        "Produção - Ênfase em Industrial": "Produção Industrial",

        # --- Redes de Empresas, Associativismo e Cooperativismo no Agronegócio ---
        "Redes de Empr.,Associativ. e Cooperat. no Agronegócio": "Redes de Empresas, Associativismo e Cooperativismo no Agronegócio",
        "Redes de Empresas, Assoc. e Cooperativismo no Agronegócio": "Redes de Empresas, Associativismo e Cooperativismo no Agronegócio",

        # --- Sistemas Biomédicos ---
        "Sistemas Biomédicos (Saúde - Modalidade Projetos, Manutenção e Operação de Aparelhos Médico-Hospitalares)": "Sistemas Biomédicos",
        "Saúde - Modalidade Projetos, Manutenção e Operação de Aparelhos Médico-Hospitalares": "Sistemas Biomédicos",
        "Saúde-Mod Projetos,Man. e Oper. de Apar. Médico-Hospit.(Noite)": "Sistemas Biomédicos",
        "Saúde-Mod Projetos,Man. e Oper. de Apar. Médico-Hospit.(Tarde)": "Sistemas Biomédicos",
        "Saúde-Mod. Proj., Manut. e Oper. de Apar. Médico-Hospitalares": "Sistemas Biomédicos",
        "Saúde-Mod. Projetos,Man. e Oper. de Apar. Médico-Hospit.(M/T)": "Sistemas Biomédicos",
        "Projetos, Manutenção e Operação de Aparelhos Médico-Hospitalares.": "Sistemas Biomédicos",

        # --- Segurança da Informação ---
        "Segurança da Informação (ASTI)": "Segurança da Informação",

        # --- Sistemas para Internet ---
        "Sistemas Para Internet": "Sistemas para Internet",
        "Sistemas Para A Internet": "Sistemas para Internet",
        "Sistemas Para Internet (Asti)": "Sistemas para Internet",

        # --- Turismo e Hospitalidade ---
        "Turismo e Hospitalidade (Gestão de Empreendimentos Turísticos e Eventos em Negócios)": "Turismo e Hospitalidade",
        "Turismo e Hospitalidade - (Gestão de Empreendimentos Turísticos e Eventos em Negócios)": "Turismo e Hospitalidade",
        "Turismo e Hospitalidade-Ênf Gest de Empr Tur e Eventos em Neg.": "Turismo e Hospitalidade",
        "Turismo e Hospit.-Ênf. em Gest. de Empr. Tur. e Ev. em Neg.(T)": "Turismo e Hospitalidade",
    }

    name_upper = name.upper()
    for variant, canonical in CURSO_MAPPING.items():
        if variant.upper() == name_upper:
            return canonical

    # Title case
    name = name.title()

    preposicoes = {
        " De ": " de ", " Da ": " da ", " Do ": " do ",
        " Dos ": " dos ", " Das ": " das ", " E ": " e ",
        " Para ": " para ", " Com ": " com ", " No ": " no ",
        " Na ": " na ", " Em ": " em ",
    }
    for word, replacement in preposicoes.items():
        name = name.replace(word, replacement)

    siglas = ["ADS", "TI", "EAD", "IT", "ASTI"]
    for sigla in siglas:
        pattern = re.compile(rf"\b{sigla}\b", re.IGNORECASE)
        name = pattern.sub(sigla, name)

    return name
