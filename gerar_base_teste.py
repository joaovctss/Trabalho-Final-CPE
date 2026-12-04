import csv
import os
import random

os.makedirs("dados", exist_ok=True)

# Escolas reais do DF pra testar antes de baixar o arquivo gigante do INEP
ESCOLAS_DF = [
    (53001080, "CEM ELEFANTE BRANCO", "Brasília (Plano Piloto)", 2, 7.1, 24, 18, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0),
    (53006546, "CED 02 DO CRUZEIRO", "Brasília (Cruzeiro)", 2, 6.9, 18, 14, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0),
    (53009120, "CEF 01 DO PLANALTO", "Brasília (Plano Piloto)", 2, 6.8, 16, 12, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0),
    (53002311, "EC 308 SUL", "Brasília (Asa Sul)", 2, 7.4, 14, 10, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0),
    (53004896, "CEM SETOR OESTE", "Brasília (Asa Sul)", 2, 6.7, 22, 15, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0),
    (53012457, "CED 01 DE TAGUATINGA", "Brasília (Taguatinga)", 2, 6.5, 20, 16, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0),
    (53014883, "CEF 04 DE SOBRADINHO", "Brasília (Sobradinho)", 2, 6.4, 12, 11, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0),
    (53018722, "CED 07 DE CEILANDIA", "Brasília (Ceilândia)", 2, 6.2, 10, 14, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0),
    (53003105, "EC 106 NORTE", "Brasília (Asa Norte)", 2, 7.2, 12, 9, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0),
    (53020115, "CEM 01 DO GAMA", "Brasília (Gama)", 2, 6.1, 8, 12, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0),
    (53022983, "CEF 02 DO GUARA", "Brasília (Guará)", 2, 6.6, 15, 13, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0),
]

OUTROS_ESTADOS = {
    "AC": "Rio Branco", "AL": "Maceió", "AP": "Macapá", "AM": "Manaus",
    "BA": "Salvador", "CE": "Fortaleza", "ES": "Vitória", "GO": "Goiânia",
    "MA": "São Luís", "MT": "Cuiabá", "MS": "Campo Grande", "MG": "Belo Horizonte",
    "PA": "Belém", "PB": "João Pessoa", "PR": "Curitiba", "PE": "Recife",
    "PI": "Teresina", "RJ": "Rio de Janeiro", "RN": "Natal", "RS": "Porto Alegre",
    "RO": "Porto Velho", "RR": "Boa Vista", "SC": "Florianópolis", "SP": "São Paulo",
    "SE": "Aracaju", "TO": "Palmas",
}

CABECALHO_CENSO = [
    "CO_ENTIDADE", "NO_ENTIDADE", "SG_UF", "NO_MUNICIPIO", "TP_DEPENDENCIA",
    "TP_SITUACAO_FUNCIONAMENTO", "IN_BIBLIOTECA", "IN_SALA_LEITURA",
    "IN_QUADRA_ESPORTES", "IN_LABORATORIO_INFORMATICA", "IN_LABORATORIO_CIENCIAS",
    "IN_INTERNET", "IN_BANDA_LARGA", "IN_REFEITORIO", "IN_AUDITORIO",
    "IN_AGUA_POTAVEL", "IN_ACESSIBILIDADE_INEXISTENTE",
    "QT_SALAS_UTILIZA_CLIMATIZADAS", "QT_EQUIP_TV",
]

linhas_censo = []
linhas_ideb = []

for item in ESCOLAS_DF:
    cod, nome, mun, dep, ideb, ar, tv, bib, leit, quad, lab_i, lab_c, net, bl, ref, aud, agua, sem_acess = item
    linhas_censo.append([
        cod, nome, "DF", mun, dep, 1, bib, leit, quad, lab_i, lab_c,
        net, bl, ref, aud, agua, sem_acess, ar, tv,
    ])
    linhas_ideb.append([cod, str(ideb).replace(".", ",")])

# Popula os outros 26 estados com dados aleatórios só pro mapa inteiro responder nos testes
random.seed(42)
codigo_seq = 60000000

for uf, capital in OUTROS_ESTADOS.items():
    for i in range(1, 13):
        codigo_seq += 1
        dep = random.choice([1, 2, 2, 3])
        nota = round(random.uniform(5.4, 7.6), 1)
        ar = random.choice([0, 4, 8, 12, 18])
        tv = random.randint(2, 16)
        linhas_censo.append([
            codigo_seq,
            f"ESCOLA ESTADUAL MODELO {uf} {i:02d}",
            uf,
            capital,
            dep,
            1,
            random.choice([0, 1, 1]),
            random.choice([0, 1]),
            random.choice([0, 1, 1]),
            random.choice([0, 1, 1]),
            random.choice([0, 1]),
            1,
            random.choice([0, 1, 1]),
            1,
            random.choice([0, 1]),
            1,
            random.choice([0, 0, 1]),
            ar,
            tv,
        ])
        linhas_ideb.append([codigo_seq, str(nota).replace(".", ",")])

# Salva usando ';' e 'latin-1' pra manter o mesmo padrão do CSV oficial do INEP
with open("dados/microdados_censo.csv", "w", newline="", encoding="latin-1") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(CABECALHO_CENSO)
    writer.writerows(linhas_censo)

with open("dados/ideb_escolas.csv", "w", newline="", encoding="latin-1") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(["ID_ESCOLA", "VL_OBSERVADO_2023"])
    writer.writerows(linhas_ideb)

print("Arquivos gerados com sucesso em dados/")