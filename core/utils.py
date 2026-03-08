import re


def normalize_fatec_name(name):
    if not name:
        return ""

    name = name.upper().strip()

    name = re.sub(
        r"^(FATEC\s+(DE\s+)?|FACULDADE\s+DE\s+TECNOLOGIA\s+(DE\s+)?)", "", name
    )
    name = re.sub(r"\(.*?\)", "", name).strip()

    if "-" in name:
        name = name.split("-")[0].strip()
    if "–" in name:
        name = name.split("–")[0].strip()

    mapping = {
        "SÃO CAETANO": "SÃO CAETANO DO SUL",
        "SAO CAETANO": "SÃO CAETANO DO SUL",
        "SAO CAETANO DO SUL": "SÃO CAETANO DO SUL",
        "JAHU": "JAÚ",
        "JAU": "JAÚ",
        "SÃO JOSÉ RIO PRETO": "SÃO JOSÉ DO RIO PRETO",
        "SUMARÉ (REGIÃO DE CAMPINAS)": "SUMARÉ",
        "DE ESPORTES": "ESPORTES",
        "PROF. ANTONIO BELIZANDRO BARBOSA REZENDE": "ITAPETININGA",
        "PROF. FERNANDO AMARAL DE ALMEIDA PRADO": "ARAÇATUBA",
        "PROF. WALDOMIRO MAY": "CRUZEIRO",
        "PROF. WILSON ROBERTO RIBEIRO DE CAMARGO": "TATUÍ",
        "PROF. JOSÉ CAMARGO": "JALES",
        "ESTUDANTE RAFAEL ALMEIDA CAMARINHA": "MARÍLIA",
        "MINISTRO RALPH BIASI": "AMERICANA",
        "RUBENS LARA": "BAIXADA SANTISTA",
        "ADIB MOISÉS DIB": "SÃO BERNARDO DO CAMPO",
        "PROF. JESSEN VIDAL": "SÃO JOSÉ DOS CAMPOS",
        "DOM PAULO EVARISTO ARNS": "ZONA SUL",
        "VICTOR CIVITA": "TATUAPÉ",
        "PADRE DANILO JOSÉ DE OLIVEIRA OHL": "BARUERI",
        "JORNALISTA OMAIR FAGUNDES DE OLIVEIRA": "BRAGANÇA PAULISTA",
        "PROF. JOSÉ ARANA VARELA": "ARARAQUARA",
        "ANTONIO BRAMBILLA": "ARARAS",
        "PROF. DR. JOSÉ LUIZ GUIMARÃES": "ASSIS",
        "PROFª. ÉDI SALVI LIMA": "BARRETOS",
        "JORGE CARAM SABBAG": "BEBEDOURO",
        "LUIGI PAPAIZ": "DIADEMA",
        "DOM AMAURY CASTANHO": "ITU",
        "DR. THOMAZ NOVELINO": "FRANCA",
        "GIULIANO CECCHETTINI": "FRANCO DA ROCHA",
        "DEPUTADO JÚLIO JULINHO MARCONDES DE MOURA": "GARÇA",
        "DEP. JULIO JULINHO MARCONDES DE MOURA": "GARÇA",
        "PROF. JOÃO MOD": "GUARATINGUETÁ",
        "DR. ARCHIMEDES LAMMOGLIA": "INDAIATUBA",
        "PASTOR ENÉAS TOGNINI": "IPIRANGA",
        "OGARI DE CASTRO PACHECO": "ITAPIRA",
        "PROF. MIGUEL REALE": "ITAQUERA",
        "MARIA EUNICE AMADEO DE ALMEIDA": "ITATIBA",
        "NILO DE STÉFANI": "JABOTICABAL",
        "PROF. FRANCISCO DE MOURA": "JACAREÍ",
        "OCTAVIO CELSO PACHECO DE ALMEIDA PRADO": "JAÚ",
        "PREF. OCTAVIO CELSO PACHECO DE ALMEIDA PRADO": "JAÚ",
        "DEPUTADO ARY FOSSEN": "JUNDIAÍ",
        "PROF. ANTONIO SEABRA": "LINS",
        "LUIZ MARCHESAN": "MATÃO",
        "MÁRIO ROBERSON DE SYLOS": "MOCOCA",
        "MÁRIO ROBERTSON DE SYLOS FILHO": "MOCOCA",
        "ARTHUR DE AZEVEDO": "MOGI MIRIM",
        "PREFEITO HIRANT SANAZAR": "OSASCO",
        "PREF. HIRANT SANAZAR": "OSASCO",
        "JOSÉ RENATO GUAYCURU SAN MARTIM": "PINDAMONHANGABA",
        "DEPUTADO ROQUE TREVISAN": "PIRACICABA",
        "DEP. ROQUE TREVISAN": "PIRACICABA",
        "SHUNJI NISHIMURA": "POMPÉIA",
        "DEPUTADO WALDYR ALCEU TRIGO": "SERTÃOZINHO",
        "DEP. WALDYR ALCEU TRIGO": "SERTÃOZINHO",
        "JOSÉ CRESPO GONZALES": "SOROCABA",
        "ANTONIO RUSSO": "SÃO CAETANO DO SUL",
        "PROFA. OLGA MALLUK DA SILVA": "SÃO JOSÉ DO RIO PRETO",
        "PROFª OLGA MALLUK DA SILVA": "SÃO JOSÉ DO RIO PRETO",
        "MARLENE MARIA MILETTA SERVIDONI": "TAQUARITINGA",
    }

    name = mapping.get(name, name)
    name = re.sub(r"^FATEC\s+", "", name)

    name_clean = (
        name.title()
        .replace(" Do ", " do ")
        .replace(" Dos ", " dos ")
        .replace(" De ", " de ")
        .replace(" Da ", " da ")
    )

    return f"Fatec {name_clean}"


def normalize_curso_name(name):
    if not name:
        return ""

    # Trata textos com espaços entre letras (ex: "S O L D A G E M")
    letras_sem_espaco = name.replace(" ", "")
    if len(name) > 3 and len(letras_sem_espaco) < len(name) / 1.5:
        name = letras_sem_espaco

    name = name.strip()

    # Apenas correções tipográficas e ortográficas — mesmo curso, grafia errada
    CURSO_MAPPING = {
        # Espaçados (vindos de PDFs com OCR ruim)
        "A G R O In D Ú S T R Ia": "Agroindústria",
        "A G R O N e G Ó C Io": "Agronegócio",
        "A L Im e N T O S": "Alimentos",
        "B Io C O M B U S T Ív e Is": "Biocombustíveis",
        "E S T R A D A S": "Estradas",
        "L O G Í S T I C A": "Logística",
        "M A R K e T In G": "Marketing",
        "S O L D A G e M": "Soldagem",
        # Erros ortográficos claros
        "Logistica": "Logística",
        "Instalações Eletricas": "Instalações Elétricas",
        "Bioenergia Sucro-Alcooleira": "Bioenergia Sucroalcooleira",
        # Abreviações de PDF (mesmo curso, texto cortado)
        "Design de Produto Com Ênfase Em Proc. de Prod. e Indust.": "Design de Produto com Ênfase em Processos de Produção e Industrialização",
        "Gestão da Sustent. Ambiental, Social e Governança Corporativa": "Gestão da Sustentabilidade Ambiental, Social e Governança Corporativa",
        # Variações de artigo/preposição no mesmo nome
        "Sistemas Para Internet": "Sistemas para Internet",
        "Sistemas Para A Internet": "Sistemas para Internet",
        "Sistemas Para Internet (Asti)": "Sistemas para Internet",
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