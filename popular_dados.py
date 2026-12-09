
import sqlite3
import random
import math
import calendar

from pathlib import Path
from datetime import date, datetime, timedelta
from collections import defaultdict

# ==========================================
# CONFIGURAÇÕES
# ==========================================

BANCO = Path(__file__).resolve().parent / "glace.db"

HOJE = date.today()

# Altere a semente para gerar outros cenários.
# Utilize None para dados diferentes a cada execução.

SEMENTE = 42

rng = random.Random(SEMENTE)

# Metas aproximadas com variação aleatória

META_FATURAMENTO = 27000 * rng.uniform(0.985, 1.015)
META_LUCRO = 20000 * rng.uniform(0.985, 1.015)
META_COMPRAS = 2000 * rng.uniform(0.95, 1.05)

META_CUSTO = META_FATURAMENTO - META_LUCRO

# ==========================================
# INSUMOS
# Unidade, embalagem, preço e estoque mínimo
# ==========================================

insumos = {
    "Farinha de trigo": ("g", 1000, 8.90, 500),
    "Açúcar refinado": ("g", 1000, 6.99, 500),
    "Ovos": ("un", 12, 17.90, 6),
    "Leite integral": ("ml", 1000, 7.49, 500),
    "Óleo de soja": ("ml", 900, 10.99, 200),
    "Manteiga": ("g", 200, 17.90, 100),
    "Chocolate em pó 50%": ("g", 200, 27.90, 100),
    "Chocolate meio amargo": ("g", 1000, 89.90, 100),
    "Leite condensado": ("g", 395, 9.49, 395),
    "Creme de leite": ("g", 200, 5.99, 200),
    "Fermento químico": ("g", 100, 8.49, 30),
    "Cenoura": ("g", 1000, 8.90, 100),
    "Coco ralado": ("g", 100, 8.99, 50),
    "Granulado": ("g", 500, 29.90, 50),
    "Leite em pó": ("g", 400, 29.90, 100),
    "Morango": ("g", 250, 14.90, 100),
    "Limão": ("g", 1000, 9.90, 100),
    "Biscoito maisena": ("g", 350, 10.90, 100),
    "Essência de baunilha": ("ml", 30, 9.90, 5),
    "Chantilly": ("ml", 1000, 32.90, 100),
    "Caixa para bolo": ("un", 10, 59.90, 2),
    "Forminha para doce": ("un", 100, 24.90, 20),
    "Pote com tampa": ("un", 25, 34.90, 5),
    "Embalagem para brownie": ("un", 10, 24.90, 3),
    "Caixa para 25 doces": ("un", 10, 39.90, 2),
    "Papel manteiga": ("g", 100, 12.90, 20)
}

# Variação individual nos preços dos insumos

insumos = {
    nome: (
        unidade,
        embalagem,
        round(preco * rng.uniform(0.94, 1.09), 2),
        minimo
    )
    for nome, (
        unidade, embalagem, preco, minimo
    ) in insumos.items()
}

# ==========================================
# RECEITAS E FICHAS TÉCNICAS
# ==========================================

receitas = {
    "Bolo de cenoura": (
        "Bolos", 60,
        "Prepare a massa de cenoura, asse "
        "e finalize com cobertura de chocolate.",
        {
            "Farinha de trigo": 240,
            "Açúcar refinado": 220,
            "Ovos": 3,
            "Óleo de soja": 120,
            "Cenoura": 250,
            "Fermento químico": 12,
            "Chocolate em pó 50%": 40,
            "Leite integral": 100,
            "Manteiga": 20,
            "Caixa para bolo": 1
        }
    ),

    "Bolo de chocolate": (
        "Bolos", 90,
        "Prepare a massa de chocolate, asse "
        "e finalize com brigadeiro.",
        {
            "Farinha de trigo": 250,
            "Açúcar refinado": 200,
            "Ovos": 3,
            "Óleo de soja": 100,
            "Leite integral": 200,
            "Chocolate em pó 50%": 90,
            "Fermento químico": 12,
            "Leite condensado": 395,
            "Creme de leite": 100,
            "Manteiga": 15,
            "Caixa para bolo": 1
        }
    ),

    "Bolo de aniversário": (
        "Bolos", 180,
        "Asse a massa, prepare o recheio de "
        "morango e finalize com chantilly.",
        {
            "Farinha de trigo": 180,
            "Açúcar refinado": 150,
            "Ovos": 4,
            "Leite integral": 100,
            "Fermento químico": 8,
            "Leite condensado": 395,
            "Creme de leite": 200,
            "Leite em pó": 80,
            "Morango": 250,
            "Chantilly": 250,
            "Essência de baunilha": 3,
            "Caixa para bolo": 1
        }
    ),

    "Brigadeiro tradicional": (
        "Doces", 40,
        "Cozinhe a massa, deixe esfriar "
        "e enrole. Rendimento: 25 unidades.",
        {
            "Leite condensado": 395 / 25,
            "Chocolate em pó 50%": 30 / 25,
            "Manteiga": 15 / 25,
            "Granulado": 80 / 25,
            "Forminha para doce": 1,
            "Caixa para 25 doces": 1 / 25
        }
    ),

    "Beijinho": (
        "Doces", 40,
        "Cozinhe com coco e manteiga. "
        "Deixe esfriar e enrole.",
        {
            "Leite condensado": 395 / 25,
            "Coco ralado": 100 / 25,
            "Manteiga": 15 / 25,
            "Forminha para doce": 1,
            "Caixa para 25 doces": 1 / 25
        }
    ),

    "Brigadeiro de leite em pó": (
        "Doces", 40,
        "Prepare a massa, deixe esfriar "
        "e enrole. Rendimento: 25 unidades.",
        {
            "Leite condensado": 395 / 25,
            "Leite em pó": 100 / 25,
            "Manteiga": 15 / 25,
            "Forminha para doce": 1,
            "Caixa para 25 doces": 1 / 25
        }
    ),

    "Brownie individual": (
        "Doces", 50,
        "Prepare a massa, asse e corte "
        "em 12 porções individuais.",
        {
            "Chocolate meio amargo": 200 / 12,
            "Manteiga": 120 / 12,
            "Açúcar refinado": 180 / 12,
            "Ovos": 3 / 12,
            "Farinha de trigo": 100 / 12,
            "Chocolate em pó 50%": 30 / 12,
            "Papel manteiga": 10 / 12,
            "Embalagem para brownie": 1
        }
    ),

    "Bolo de pote": (
        "Sobremesas", 90,
        "Prepare a massa e o recheio. "
        "Monte em 8 potes individuais.",
        {
            "Farinha de trigo": 200 / 8,
            "Açúcar refinado": 150 / 8,
            "Ovos": 3 / 8,
            "Óleo de soja": 80 / 8,
            "Leite integral": 150 / 8,
            "Fermento químico": 10 / 8,
            "Chocolate em pó 50%": 60 / 8,
            "Leite condensado": 790 / 8,
            "Creme de leite": 400 / 8,
            "Pote com tampa": 1
        }
    ),

    "Torta de limão": (
        "Sobremesas", 90,
        "Prepare a base de biscoito, adicione "
        "o recheio de limão e refrigere.",
        {
            "Biscoito maisena": 200,
            "Manteiga": 100,
            "Leite condensado": 395,
            "Creme de leite": 200,
            "Limão": 250,
            "Chantilly": 150,
            "Caixa para bolo": 1
        }
    ),

    "Pudim tradicional": (
        "Sobremesas", 90,
        "Prepare o caramelo e a mistura. "
        "Asse em banho-maria e refrigere.",
        {
            "Leite condensado": 395,
            "Leite integral": 400,
            "Ovos": 3,
            "Açúcar refinado": 150,
            "Caixa para bolo": 1
        }
    )
}

# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def mes_deslocado(d, delta):

    ano, mes = divmod(
        d.year * 12 + d.month - 1 + delta,
        12
    )

    return date(ano, mes + 1, 1)


# Conversão de preço da embalagem
# para preço por g, ml ou unidade.

unitarios = {
    nome: dados[2] / dados[1]
    for nome, dados in insumos.items()
}


def custo_receita(nome):

    return sum(
        quantidade * unitarios[ingrediente]
        for ingrediente, quantidade
        in receitas[nome][3].items()
    )


# ==========================================
# HISTÓRICO DE 60 MESES
# ==========================================

meses = [
    mes_deslocado(HOJE, i)
    for i in range(-59, 1)
]

INICIO = meses[0]

# Sazonalidade da confeitaria

sazonalidade = {
    1: 0.70,
    2: 0.76,
    3: 0.95,
    4: 1.20,
    5: 1.40,
    6: 1.15,
    7: 0.85,
    8: 1.10,
    9: 0.90,
    10: 1.15,
    11: 1.25,
    12: 1.50
}

# Anos com desempenhos diferentes

fator_anual = {
    ano: rng.uniform(0.83, 1.17)
    for ano in sorted({
        mes.year for mes in meses
    })
}

pesos_mensais = []

for j, mes in enumerate(meses):

    crescimento = 0.65 + 0.70 * j / 59

    ruido = rng.uniform(0.55, 1.45)

    # Meses excepcionalmente ruins
    if rng.random() < 0.12:
        ruido *= rng.uniform(0.30, 0.65)

    # Meses excepcionalmente bons
    elif rng.random() < 0.15:
        ruido *= rng.uniform(1.15, 1.40)

    peso = (
        sazonalidade[mes.month]
        * crescimento
        * fator_anual[mes.year]
        * ruido
    )

    # Mês atual ainda não concluído

    if j == 59:

        dias_mes = calendar.monthrange(
            mes.year, mes.month
        )[1]

        peso *= HOJE.day / dias_mes

    pesos_mensais.append(peso)

soma_pesos = sum(pesos_mensais)

# ==========================================
# CLIENTES FICTÍCIOS
# ==========================================

clientes = [
    f"{nome} {sobrenome}"
    for nome in [
        "Ana", "Mariana", "Juliana",
        "Camila", "Beatriz", "Renata",
        "Lucas", "Rafael", "Fernanda",
        "Patricia", "Amanda", "Carolina"
    ]
    for sobrenome in [
        "Silva", "Costa", "Santos",
        "Oliveira"
    ]
]

pesos_clientes = [
    rng.uniform(0.4, 3.5)
    for _ in clientes
]

nomes_receitas = list(receitas)

pesos_receitas = [
    17, 15, 5, 14, 10,
    8, 10, 13, 4, 4
]

# ==========================================
# GERAÇÃO DOS PEDIDOS
# ==========================================

def candidato():

    nome = rng.choices(
        nomes_receitas,
        weights=pesos_receitas,
        k=1
    )[0]

    if nome.startswith(
        ("Brigadeiro", "Beijinho")
    ):

        quantidade = rng.choices(
            [10, 15, 20, 25, 30, 50],
            weights=[15, 15, 25, 25, 15, 5],
            k=1
        )[0]

    elif nome in (
        "Brownie individual",
        "Bolo de pote"
    ):

        quantidade = rng.choices(
            [1, 2, 3, 4, 6, 8],
            weights=[15, 30, 20, 20, 10, 5],
            k=1
        )[0]

    else:

        quantidade = rng.choices(
            [1, 2],
            weights=[97, 3],
            k=1
        )[0]

    return (
        nome,
        quantidade,
        custo_receita(nome) * quantidade
    )


entregues = []

custo_acumulado = 0
alvo_acumulado = 0

for j, mes in enumerate(meses):

    orcamento_mes = (
        META_CUSTO
        * pesos_mensais[j]
        / soma_pesos
    )

    alvo_acumulado += orcamento_mes

    ultimo_dia = min(
        HOJE,
        mes_deslocado(mes, 1)
        - timedelta(days=1)
    )

    # Permite que o volume mensal varie
    # sem obrigar valores mensais idênticos.

    tolerancia = rng.uniform(1, 15)

    while custo_acumulado < (
        alvo_acumulado - tolerancia
    ):

        restante = (
            alvo_acumulado
            - custo_acumulado
        )

        candidatos = [
            candidato()
            for _ in range(12)
        ]

        validos = [
            item for item in candidatos
            if item[2] <= restante + 15
        ]

        if validos:

            nome, quantidade, custo = (
                rng.choice(validos)
            )

        else:

            nome, quantidade, custo = min(
                candidatos,
                key=lambda item: item[2]
            )

        # Datas irregulares ao longo do mês

        entrega = mes + timedelta(
            days=rng.randrange(
                (ultimo_dia - mes).days + 1
            )
        )

        pedido = max(
            INICIO,
            entrega - timedelta(
                days=rng.randint(1, 6)
            )
        )

        cliente = rng.choices(
            clientes,
            weights=pesos_clientes,
            k=1
        )[0]

        entregues.append({
            "cliente": cliente,
            "pedido": pedido,
            "entrega": entrega,
            "receita": nome,
            "quantidade": quantidade,
            "custo": custo,
            "preco": 0
        })

        custo_acumulado += custo

# ==========================================
# PREÇOS DE VENDA
# Margens diferentes para cada produto
# ==========================================

markup = {
    "Bolo de cenoura": 3.30,
    "Bolo de chocolate": 3.35,
    "Bolo de aniversário": 3.65,
    "Brigadeiro tradicional": 4.40,
    "Beijinho": 4.20,
    "Brigadeiro de leite em pó": 4.30,
    "Brownie individual": 3.80,
    "Bolo de pote": 3.90,
    "Torta de limão": 3.50,
    "Pudim tradicional": 3.60
}

precos_base = {
    nome: (
        custo_receita(nome)
        * markup[nome]
        * rng.uniform(0.95, 1.08)
    )
    for nome in receitas
}

# Reajustes históricos diferentes
# para cada ano.

reajuste_anual = {
    ano: rng.uniform(0.025, 0.065)
    for ano in sorted({
        mes.year for mes in meses
    })
}

for pedido in entregues:

    nome = pedido["receita"]

    anos = (
        HOJE - pedido["pedido"]
    ).days / 365.25

    reajuste = reajuste_anual[
        pedido["pedido"].year
    ]

    preco = (
        precos_base[nome]
        / ((1 + reajuste) ** anos)
    )

    # Descontos e pequenas alterações
    # no valor de venda.

    preco *= rng.uniform(0.94, 1.06)

    if rng.random() < 0.12:
        preco *= rng.uniform(0.85, 0.97)

    pedido["preco"] = preco

# ==========================================
# AJUSTE APROXIMADO DO FATURAMENTO
# Sem forçar centavos exatos
# ==========================================

faturamento_estimado = sum(
    pedido["quantidade"] * pedido["preco"]
    for pedido in entregues
)

fator_venda = (
    META_FATURAMENTO
    / faturamento_estimado
)

for pedido in entregues:

    preco = (
        pedido["preco"] * fator_venda
    )

    # Mistura preços inteiros, comerciais
    # e valores com centavos.

    tipo = rng.random()

    if tipo < 0.35:

        preco = round(preco * 2) / 2

    elif tipo < 0.65:

        preco = round(preco, 1)

    else:

        preco = round(preco, 2)

    pedido["preco"] = max(
        0.50, preco
    )

precos = {
    nome: round(
        preco * fator_venda, 2
    )
    for nome, preco in precos_base.items()
}

# ==========================================
# SIMULAÇÃO DO ESTOQUE E DAS COMPRAS
# ==========================================

estoque = defaultdict(float)

historico_precos = []

ultima_compra = {}

pereciveis = {
    "Morango": 3,
    "Leite integral": 7,
    "Cenoura": 14,
    "Limão": 14,
    "Ovos": 21
}

inflacao_insumos = {
    nome: rng.uniform(0.035, 0.11)
    for nome in insumos
}


def verificar_validade(dia):

    for nome, validade in pereciveis.items():

        if nome not in ultima_compra:
            continue

        dias = (
            dia - ultima_compra[nome]
        ).days

        if dias >= validade:
            estoque[nome] = 0


def comprar(nome, necessario, dia):

    unidade, embalagem, preco, minimo = (
        insumos[nome]
    )

    embalagens = max(
        1,
        math.ceil(
            necessario / embalagem
        )
    )

    quantidade = (
        embalagens * embalagem
    )

    anos = max(
        0,
        (HOJE - dia).days / 365.25
    )

    inflacao = inflacao_insumos[nome]

    preco_historico = (
        preco
        / ((1 + inflacao) ** anos)
        * rng.uniform(0.88, 1.12)
    )

    if nome == "Morango":

        preco_historico *= (
            0.85
            if dia.month in (6, 7, 8, 9)
            else 1.12
        )

    preco_historico = round(
        preco_historico, 2
    )

    custo_unitario = (
        preco_historico / embalagem
    )

    estoque[nome] += quantidade

    ultima_compra[nome] = dia

    historico_precos.append((
        nome,
        custo_unitario,
        dia
    ))


# Estoque inicial pequeno

for nome, dados in insumos.items():

    if nome not in pereciveis:

        comprar(
            nome,
            dados[1],
            INICIO
        )

# Consumo histórico em ordem cronológica

entregues.sort(
    key=lambda pedido: pedido["entrega"]
)

for pedido in entregues:

    dia = pedido["entrega"]

    verificar_validade(dia)

    nome = pedido["receita"]

    ficha = receitas[nome][3]

    for ingrediente, medida in ficha.items():

        necessario = (
            medida * pedido["quantidade"]
        )

        if estoque[ingrediente] < necessario:

            comprar(
                ingrediente,
                necessario
                - estoque[ingrediente],
                dia
            )

        estoque[ingrediente] -= necessario

verificar_validade(HOJE)

# Normalização das unidades de estoque

for nome, dados in insumos.items():

    if dados[0] == "un":

        estoque[nome] = math.floor(
            max(0, estoque[nome])
        )

    else:

        estoque[nome] = round(
            max(0, estoque[nome]),
            3
        )

# ==========================================
# PEDIDOS PENDENTES
# Encomendas distribuídas em datas futuras
# ==========================================

modelos_pendentes = [
    (
        "Comissão de formatura",
        12,
        {
            "Brigadeiro tradicional": 180,
            "Beijinho": 120,
            "Brownie individual": 36
        }
    ),

    (
        "Evento corporativo",
        29,
        {
            "Brigadeiro de leite em pó": 120,
            "Brigadeiro tradicional": 150,
            "Bolo de pote": 42,
            "Bolo de aniversário": 4
        }
    ),

    (
        "Festa de aniversário coletiva",
        51,
        {
            "Torta de limão": 5,
            "Pudim tradicional": 4,
            "Brownie individual": 54,
            "Bolo de chocolate": 5,
            "Bolo de cenoura": 3
        }
    )
]


def montar_pendentes(fator):

    resultado = []

    for cliente, dias, itens in modelos_pendentes:

        novos_itens = {}

        for nome, quantidade in itens.items():

            qtd = quantidade * fator

            if nome.startswith(
                ("Brigadeiro", "Beijinho")
            ):

                qtd = max(
                    5,
                    round(qtd / 5) * 5
                )

            else:

                qtd = max(
                    1, round(qtd)
                )

            novos_itens[nome] = qtd

        resultado.append((
            cliente,
            dias,
            novos_itens
        ))

    return resultado


def calcular_demanda(pendentes):

    demanda = defaultdict(float)

    for _, _, itens in pendentes:

        for nome, quantidade in itens.items():

            ficha = receitas[nome][3]

            for ingrediente, medida in ficha.items():

                demanda[ingrediente] += (
                    quantidade * medida
                )

    return demanda


def previsao_compras(pendentes):

    demanda = calcular_demanda(
        pendentes
    )

    return sum(
        max(
            0,
            quantidade - estoque[nome]
        ) * unitarios[nome]

        for nome, quantidade
        in demanda.items()
    )


# Ajusta o tamanho das encomendas,
# em vez de inventar o saldo do estoque.

opcoes = []

for passo in range(20, 401):

    fator = passo / 100

    opcao = montar_pendentes(fator)

    valor = previsao_compras(opcao)

    if 1900 <= valor <= 2100:

        opcoes.append((
            opcao,
            valor
        ))

if opcoes:

    pendentes, _ = min(
        opcoes,
        key=lambda item: abs(
            item[1] - META_COMPRAS
        )
    )

else:

    raise ValueError(
        "Não foi possível gerar encomendas "
        "com previsão de compras adequada."
    )

# ==========================================
# CONEXÃO E BACKUP
# ==========================================

if not BANCO.is_file():

    raise FileNotFoundError(
        f"Banco não encontrado: {BANCO}"
    )

backup = BANCO.with_name(
    f"glace_backup_"
    f"{datetime.now():%Y%m%d_%H%M%S_%f}.db"
)

conn = sqlite3.connect(BANCO)

conn.execute(
    "PRAGMA foreign_keys = ON"
)

try:

    with sqlite3.connect(backup) as b:

        conn.backup(b)

    print(
        f"Backup criado: {backup.name}"
    )

    with conn:

        conn.execute(
            "BEGIN IMMEDIATE"
        )

        # ==================================
        # LIMPEZA COMPLETA DO BANCO
        # ==================================

        tabelas = [
            "itens_pedido",
            "pedidos",
            "receita_ingredientes",
            "historico_precos",
            "gtin_ingredientes",
            "receitas",
            "categorias_receitas",
            "ingredientes",
            "custos_operacionais"
        ]

        for tabela in tabelas:

            conn.execute(
                f'DELETE FROM "{tabela}"'
            )

            print(
                f"Tabela limpa: {tabela}"
            )

        existe_sequence = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'sqlite_sequence'
        """).fetchone()

        if existe_sequence:

            conn.executemany("""
                DELETE FROM sqlite_sequence
                WHERE name = ?
            """, [
                (tabela,)
                for tabela in tabelas
            ])

        # ==================================
        # CADASTRO DOS INSUMOS
        # ==================================

        ids = {}

        for nome, dados in insumos.items():

            unidade, embalagem, preco, minimo = dados

            ids[nome] = conn.execute("""
                INSERT INTO ingredientes (
                    nome,
                    quantidade,
                    un_medida,
                    custo_medio_base,
                    estoque_minimo
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                nome,
                estoque[nome],
                unidade,
                unitarios[nome],
                minimo
            )).lastrowid

        # ==================================
        # CADASTRO DAS CATEGORIAS
        # ==================================

        categorias = {}

        for nome in [
            "Bolos",
            "Doces",
            "Sobremesas"
        ]:

            categorias[nome] = conn.execute("""
                INSERT INTO categorias_receitas (
                    nome
                )
                VALUES (?)
            """, (nome,)).lastrowid

        # ==================================
        # CADASTRO DAS RECEITAS
        # ==================================

        rid = {}

        for nome, dados in receitas.items():

            categoria, tempo, preparo, ficha = dados

            rid[nome] = conn.execute("""
                INSERT INTO receitas (
                    categoria_id,
                    nome,
                    preco_venda,
                    tempo,
                    preparo
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                categorias[categoria],
                nome,
                precos[nome],
                tempo,
                preparo
            )).lastrowid

            conn.executemany("""
                INSERT INTO receita_ingredientes (
                    receita_id,
                    ingrediente_id,
                    quantidade
                )
                VALUES (?, ?, ?)
            """, [
                (
                    rid[nome],
                    ids[ingrediente],
                    quantidade
                )
                for ingrediente, quantidade
                in ficha.items()
            ])

        # ==================================
        # HISTÓRICO DE PREÇOS
        # ==================================

        for nome, preco, dia in historico_precos:

            conn.execute("""
                INSERT INTO historico_precos (
                    ingrediente_id,
                    preco_unitario,
                    data_registro
                )
                VALUES (?, ?, ?)
            """, (
                ids[nome],
                preco,
                dia.isoformat()
            ))

        # Preço de referência atual

        for nome in insumos:

            conn.execute("""
                INSERT INTO historico_precos (
                    ingrediente_id,
                    preco_unitario,
                    data_registro
                )
                VALUES (?, ?, ?)
            """, (
                ids[nome],
                unitarios[nome],
                HOJE.isoformat()
            ))

        # ==================================
        # FUNÇÃO PARA GRAVAR PEDIDOS
        # ==================================

        def gravar(
            cliente,
            pedido,
            entrega,
            status,
            itens
        ):

            total = round(
                sum(
                    quantidade * preco
                    for nome, quantidade, preco
                    in itens
                ),
                2
            )

            pid = conn.execute("""
                INSERT INTO pedidos (
                    cliente_nome,
                    data_pedido,
                    data_entrega,
                    status,
                    valor_total
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                cliente,
                pedido.isoformat(),
                entrega.isoformat(),
                status,
                total
            )).lastrowid

            conn.executemany("""
                INSERT INTO itens_pedido (
                    pedido_id,
                    receita_id,
                    quantidade,
                    preco_unitario
                )
                VALUES (?, ?, ?, ?)
            """, [
                (
                    pid,
                    rid[nome],
                    quantidade,
                    preco
                )
                for nome, quantidade, preco
                in itens
            ])

        # ==================================
        # PEDIDOS ENTREGUES
        # ==================================

        faturamento_mensal = defaultdict(float)

        for pedido in entregues:

            gravar(
                pedido["cliente"],
                pedido["pedido"],
                pedido["entrega"],
                "Entregue",
                [
                    (
                        pedido["receita"],
                        pedido["quantidade"],
                        pedido["preco"]
                    )
                ]
            )

            mes = pedido["entrega"].strftime(
                "%Y-%m"
            )

            faturamento_mensal[mes] += (
                pedido["quantidade"]
                * pedido["preco"]
            )

        # ==================================
        # PEDIDOS CANCELADOS
        # ==================================

        total_cancelados = rng.randint(7, 15)

        for _ in range(total_cancelados):

            nome, quantidade, _ = candidato()

            dia = INICIO + timedelta(
                days=rng.randint(
                    0,
                    (HOJE - INICIO).days
                )
            )

            gravar(
                rng.choice(clientes),
                dia,
                dia + timedelta(
                    days=rng.randint(1, 5)
                ),
                "Cancelado",
                [
                    (
                        nome,
                        quantidade,
                        precos[nome]
                    )
                ]
            )

        # ==================================
        # PEDIDOS PENDENTES
        # ==================================

        for cliente, dias, itens in pendentes:

            gravar(
                cliente,
                HOJE,
                HOJE + timedelta(days=dias),
                "Pendente",
                [
                    (
                        nome,
                        quantidade,
                        round(
                            precos[nome]
                            * rng.uniform(0.75, 0.90),
                            2
                        )
                    )
                    for nome, quantidade
                    in itens.items()
                ]
            )

        # ==================================
        # DESPESAS OPERACIONAIS
        # Com ruído e variação mensal
        # ==================================

        despesas = [
            ("energia", "Energia", 20, 35),
            ("gas", "Gás", 15, 25),
            ("agua", "Água", 5, 10),
            ("limpeza", "Limpeza", 8, 15),
            ("marketing", "Divulgação", 0, 12)
        ]

        for mes in meses:

            referencia = mes.strftime(
                "%Y-%m"
            )

            anos = (
                HOJE - mes
            ).days / 365.25

            inflacao = (
                1.05 ** anos
            )

            vendas = faturamento_mensal[
                referencia
            ]

            # Despesas variam conforme
            # a quantidade de vendas.

            atividade = max(
                0.45,
                min(
                    1.65,
                    0.65 + vendas / 1000
                )
            )

            for chave, nome, minimo, maximo in despesas:

                valor = (
                    rng.uniform(minimo, maximo)
                    / inflacao
                    * atividade
                    * rng.uniform(0.80, 1.20)
                )

                # Nem todo mês tem divulgação.

                if (
                    chave == "marketing"
                    and rng.random() < 0.40
                ):

                    continue

                # Compras pontuais de limpeza.

                if (
                    chave == "limpeza"
                    and rng.random() < 0.08
                ):

                    valor += rng.uniform(12, 30)

                # Gás e energia podem variar
                # bastante entre os meses.

                if (
                    chave in ("gas", "energia")
                    and rng.random() < 0.10
                ):

                    valor *= rng.uniform(1.15, 1.50)

                if mes.year == HOJE.year and mes.month == HOJE.month:

                    valor *= (
                        HOJE.day
                        / calendar.monthrange(
                            mes.year,
                            mes.month
                        )[1]
                    )

                valor = round(valor, 2)

                if valor <= 0:
                    continue

                conn.execute("""
                    INSERT INTO custos_operacionais (
                        mes_referencia,
                        categoria_key,
                        categoria_nome,
                        valor
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    referencia,
                    chave,
                    nome,
                    valor
                ))

            print(
                f"Mês {referencia}: "
                f"{moeda(vendas)} em vendas"
            )

        # ==================================
        # VALIDAÇÃO DO FATURAMENTO
        # E DO CUSTO DOS INGREDIENTES
        # ==================================

        fat, custo_total = conn.execute("""
            WITH C AS (

                SELECT
                    ri.receita_id,

                    SUM(
                        ri.quantidade
                        * i.custo_medio_base
                    ) AS custo

                FROM receita_ingredientes ri

                JOIN ingredientes i
                    ON i.id = ri.ingrediente_id

                GROUP BY ri.receita_id
            )

            SELECT
                SUM(
                    ip.quantidade
                    * ip.preco_unitario
                ),

                SUM(
                    ip.quantidade * C.custo
                )

            FROM itens_pedido ip

            JOIN pedidos p
                ON p.id = ip.pedido_id

            JOIN C
                ON C.receita_id = ip.receita_id

            WHERE p.status = 'Entregue'

        """).fetchone()

        lucro = fat - custo_total

        # ==================================
        # VALIDAÇÃO DA PREVISÃO DE COMPRAS
        # ==================================

        compras = conn.execute("""
            WITH D AS (

                SELECT
                    ri.ingrediente_id,

                    SUM(
                        ip.quantidade
                        * ri.quantidade
                    ) AS necessario

                FROM itens_pedido ip

                JOIN pedidos p
                    ON p.id = ip.pedido_id

                JOIN receita_ingredientes ri
                    ON ri.receita_id = ip.receita_id

                WHERE p.status NOT IN (
                    'Entregue',
                    'Cancelado'
                )

                GROUP BY ri.ingrediente_id
            )

            SELECT SUM(
                MAX(
                    0,
                    D.necessario - i.quantidade
                ) * i.custo_medio_base
            )

            FROM D

            JOIN ingredientes i
                ON i.id = D.ingrediente_id

        """).fetchone()[0]

        operacionais = conn.execute("""
            SELECT COALESCE(SUM(valor), 0)
            FROM custos_operacionais
        """).fetchone()[0]

        # ==================================
        # VALIDAÇÃO POR FAIXAS
        # Não exige valores exatos
        # ==================================

        verificacoes = [
            (
                "Faturamento",
                fat,
                26500,
                27500
            ),
            (
                "Lucro bruto",
                lucro,
                19500,
                20500
            ),
            (
                "Previsão de compras",
                compras,
                1900,
                2100
            )
        ]

        for nome, valor, minimo, maximo in verificacoes:

            if not minimo <= valor <= maximo:

                raise ValueError(
                    f"{nome} fora da faixa: "
                    f"{moeda(valor)}. "
                    f"Esperado entre "
                    f"{moeda(minimo)} e "
                    f"{moeda(maximo)}."
                )

        # ==================================
        # INTEGRIDADE DO BANCO
        # ==================================

        erros = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if erros:

            raise ValueError(
                f"Erros de integridade: {erros}"
            )

        invalidos = conn.execute("""
            SELECT COUNT(*)
            FROM ingredientes
            WHERE quantidade < 0
            OR custo_medio_base <= 0
        """).fetchone()[0]

        if invalidos:

            raise ValueError(
                "Foram encontrados insumos inválidos."
            )

    # ======================================
    # RELATÓRIO FINAL
    # ======================================

    print("\n" + "=" * 65)
    print("GLACE - BANCO POPULADO COM SUCESSO")
    print("=" * 65)

    print(f"Período: {INICIO} até {HOJE}")
    print(f"Insumos: {len(insumos)}")
    print(f"Receitas: {len(receitas)}")
    print(f"Pedidos entregues: {len(entregues)}")
    print(f"Pedidos pendentes: {len(pendentes)}")
    print(f"Pedidos cancelados: {total_cancelados}")

    print("-" * 65)

    print(
        f"Faturamento: {moeda(fat)}"
    )

    print(
        f"Custo dos ingredientes: "
        f"{moeda(custo_total)}"
    )

    print(
        f"Lucro bruto: {moeda(lucro)}"
    )

    print(
        f"Margem bruta: "
        f"{lucro / fat * 100:.2f}%"
    )

    print(
        f"Previsão de compras: "
        f"{moeda(compras)}"
    )

    print(
        f"Custos operacionais: "
        f"{moeda(operacionais)}"
    )

    print(
        f"Resultado operacional: "
        f"{moeda(lucro - operacionais)}"
    )

    print("-" * 65)

    print(f"Backup: {backup.name}")

    print("=" * 65)

except Exception as erro:

    conn.rollback()

    print("\nERRO AO POPULAR O BANCO:")
    print(erro)

    print(
        "As alterações não confirmadas "
        "foram desfeitas."
    )

    print(
        f"Backup: {backup.name}"
    )

    raise

finally:

    conn.close()
