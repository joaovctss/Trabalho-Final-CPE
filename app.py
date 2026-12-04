import os
from flask import Flask, jsonify, render_template
from dados_inep import (
    carregar_censo_como_dicionario,
    carregar_ideb_como_dicionario,
    cruzar_bases_por_uf,
    indexar_notas_ideb,
    obter_top10_estado,
)

app = Flask(__name__)

PASTA_DADOS = os.path.join(os.path.dirname(__file__), "dados")
CAMINHO_CENSO = os.path.join(PASTA_DADOS, "microdados_censo.csv")
CAMINHO_IDEB = os.path.join(PASTA_DADOS, "ideb_escolas.csv")

ESTADOS_BRASIL = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal (Brasília)",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins",
}


# Carrega e cruza os dados uma única vez quando o servidor sobe pra não travar a cada clique no mapa
def inicializar_base():
    if not os.path.exists(CAMINHO_CENSO) or not os.path.exists(CAMINHO_IDEB):
        return {}
    censo_dict = carregar_censo_como_dicionario(CAMINHO_CENSO)
    ideb_dict = carregar_ideb_como_dicionario(CAMINHO_IDEB)
    mapa_ideb = indexar_notas_ideb(ideb_dict)
    return cruzar_bases_por_uf(censo_dict, mapa_ideb)


BASE_ESCOLAS_POR_UF = inicializar_base()


@app.route("/")
def index():
    return render_template("index.html", estados=ESTADOS_BRASIL)


# Rota que o JS chama via fetch toda vez que o usuário clica num estado
@app.route("/api/ranking/<uf>")
def api_ranking_uf(uf):
    sigla = uf.strip().upper()
    if sigla not in ESTADOS_BRASIL:
        return jsonify({"erro": "UF inválida"}), 404

    top10 = obter_top10_estado(BASE_ESCOLAS_POR_UF, sigla)
    total_avaliadas = len(BASE_ESCOLAS_POR_UF.get(sigla, []))

    media_ideb = 0.0
    com_ar = 0
    com_biblioteca = 0

    if top10:
        soma_ideb = sum(e["ideb"] for e in top10)
        media_ideb = round(soma_ideb / len(top10), 2)
        com_ar = sum(1 for e in top10 if e["infraestrutura"]["ar_condicionado"])
        com_biblioteca = sum(1 for e in top10 if e["infraestrutura"]["biblioteca"])

    return jsonify(
        {
            "uf": sigla,
            "estado_nome": ESTADOS_BRASIL[sigla],
            "total_escolas_avaliadas": total_avaliadas,
            "resumo_top10": {
                "media_ideb": media_ideb,
                "escolas_com_ar": com_ar,
                "escolas_com_biblioteca": com_biblioteca,
            },
            "ranking": top10,
        }
    )


if __name__ == "__main__":
    app.run(debug=True)