import pandas as pd

# Pega só as colunas que interessam pro script não estourar a RAM 
COLUNAS_CENSO = [
    "CO_ENTIDADE",
    "NO_ENTIDADE",
    "SG_UF",
    "NO_MUNICIPIO",
    "TP_DEPENDENCIA",
    "TP_SITUACAO_FUNCIONAMENTO",
    "IN_BIBLIOTECA",
    "IN_SALA_LEITURA",
    "IN_QUADRA_ESPORTES",
    "IN_LABORATORIO_INFORMATICA",
    "IN_LABORATORIO_CIENCIAS",
    "IN_INTERNET",
    "IN_BANDA_LARGA",
    "IN_REFEITORIO",
    "IN_AUDITORIO",
    "IN_AGUA_POTAVEL",
    "IN_ACESSIBILIDADE_INEXISTENTE",
    "QT_SALAS_UTILIZA_CLIMATIZADAS",
    "QT_EQUIP_TV",
]

COLUNAS_IDEB = [
    "ID_ESCOLA",
    "VL_OBSERVADO_2023",
]

# Rede 4 é privada, então fica de fora
REDE_ENSINO = {
    1: "Federal",
    2: "Estadual / Distrital",
    3: "Municipal",
}


def carregar_censo_como_dicionario(caminho_csv):
    # O pandas entra só aqui pra ler o CSV pesado e já devolver lista de dicionários
    df = pd.read_csv(
        caminho_csv,
        sep=";",
        encoding="latin-1",
        usecols=lambda col: col in COLUNAS_CENSO,
        low_memory=False,
    )
    df = df.fillna(0)
    return df.to_dict(orient="records")


def carregar_ideb_como_dicionario(caminho_csv):
    df = pd.read_csv(
        caminho_csv,
        sep=";",
        encoding="latin-1",
        usecols=lambda col: col in COLUNAS_IDEB,
        low_memory=False,
    )
    df = df.dropna(subset=["ID_ESCOLA", "VL_OBSERVADO_2023"])
    return df.to_dict(orient="records")


def indexar_notas_ideb(registros_ideb):
    # Monta um dicionário {codigo_inep: nota} pra evitar fazer loop dentro de loop depois
    mapa_ideb = {}
    for linha in registros_ideb:
        codigo = int(linha["ID_ESCOLA"])
        # Planilha do governo vem com vírgula e às vezes tem "-" nas escolas sem nota
        valor_bruto = str(linha["VL_OBSERVADO_2023"]).replace(",", ".").strip()
        try:
            nota = float(valor_bruto)
        except ValueError:
            continue

        # Se a escola tiver nota de anos iniciais e finais, fica com a maior
        if codigo not in mapa_ideb or nota > mapa_ideb[codigo]:
            mapa_ideb[codigo] = nota

    return mapa_ideb


def _flag_ativa(registro, chave):
    try:
        return int(float(registro.get(chave, 0))) == 1
    except (ValueError, TypeError):
        return False


def _quantidade(registro, chave):
    try:
        valor = int(float(registro.get(chave, 0)))
        return valor if valor > 0 else 0
    except (ValueError, TypeError):
        return 0


def cruzar_bases_por_uf(registros_censo, mapa_ideb):
    escolas_por_uf = {}

    for escola in registros_censo:
        situacao = _quantidade(escola, "TP_SITUACAO_FUNCIONAMENTO")
        dependencia = _quantidade(escola, "TP_DEPENDENCIA")

        # Filtra só escolas ativas (1) e da rede pública
        if situacao != 1 or dependencia not in REDE_ENSINO:
            continue

        codigo = _quantidade(escola, "CO_ENTIDADE")
        if codigo not in mapa_ideb:
            continue

        uf = str(escola.get("SG_UF", "")).strip().upper()
        if not uf:
            continue

        salas_climatizadas = _quantidade(escola, "QT_SALAS_UTILIZA_CLIMATIZADAS")
        qtd_tvs = _quantidade(escola, "QT_EQUIP_TV")
        sem_acessibilidade = _flag_ativa(escola, "IN_ACESSIBILIDADE_INEXISTENTE")

        infraestrutura = {
            "ar_condicionado": salas_climatizadas > 0,
            "qtd_salas_climatizadas": salas_climatizadas,
            "biblioteca": _flag_ativa(escola, "IN_BIBLIOTECA"),
            "sala_leitura": _flag_ativa(escola, "IN_SALA_LEITURA"),
            "tv": qtd_tvs > 0,
            "qtd_tvs": qtd_tvs,
            "quadra_esportes": _flag_ativa(escola, "IN_QUADRA_ESPORTES"),
            "lab_informatica": _flag_ativa(escola, "IN_LABORATORIO_INFORMATICA"),
            "lab_ciencias": _flag_ativa(escola, "IN_LABORATORIO_CIENCIAS"),
            "internet": _flag_ativa(escola, "IN_INTERNET"),
            "banda_larga": _flag_ativa(escola, "IN_BANDA_LARGA"),
            "refeitorio": _flag_ativa(escola, "IN_REFEITORIO"),
            "auditorio": _flag_ativa(escola, "IN_AUDITORIO"),
            "agua_potavel": _flag_ativa(escola, "IN_AGUA_POTAVEL"),
            # No censo, 1 significa que NÃO tem acessibilidade, por isso precisa inverter
            "acessibilidade": not sem_acessibilidade,
        }

        itens_avaliados = [
            infraestrutura["ar_condicionado"],
            infraestrutura["biblioteca"],
            infraestrutura["sala_leitura"],
            infraestrutura["tv"],
            infraestrutura["quadra_esportes"],
            infraestrutura["lab_informatica"],
            infraestrutura["lab_ciencias"],
            infraestrutura["internet"],
            infraestrutura["banda_larga"],
            infraestrutura["refeitorio"],
            infraestrutura["auditorio"],
            infraestrutura["agua_potavel"],
            infraestrutura["acessibilidade"],
        ]

        total_presentes = sum(1 for item in itens_avaliados if item)
        indice_infra = round((total_presentes / len(itens_avaliados)) * 100, 1)

        ficha_escola = {
            "codigo_inep": codigo,
            "nome": str(escola.get("NO_ENTIDADE", "")).strip(),
            "uf": uf,
            "municipio": str(escola.get("NO_MUNICIPIO", "")).strip(),
            "rede": REDE_ENSINO[dependencia],
            "ideb": round(mapa_ideb[codigo], 2),
            "indice_infra": indice_infra,
            "itens_presentes": total_presentes,
            "total_itens": len(itens_avaliados),
            "infraestrutura": infraestrutura,
        }

        if uf not in escolas_por_uf:
            escolas_por_uf[uf] = []
        escolas_por_uf[uf].append(ficha_escola)

    return escolas_por_uf


def obter_top10_estado(escolas_por_uf, uf):
    lista_estado = escolas_por_uf.get(uf.upper(), [])
    # Ordena pela nota do IDEB e usa a porcentagem de infraestrutura pra desempatar
    ordenadas = sorted(
        lista_estado,
        key=lambda item: (item["ideb"], item["indice_infra"]),
        reverse=True,
    )
    return ordenadas[:10]