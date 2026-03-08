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
