"""Pruebas unitarias (pytest). Ejecutar con:  python -m pytest -q"""
import pytest
from algoritmos import *

import random
from itertools import product
from math import ceil

# ---------------------------------------------------------------- 1. casos disenados
casos = [
    # nombre, tamanos, C, k, esperado
    ("ejemplo del enunciado k=2", [6, 5, 4, 3, 2], 10, 2, True),
    ("ejemplo del enunciado k=1", [6, 5, 4, 3, 2], 10, 1, False),
    ("ejemplo del enunciado k=5", [6, 5, 4, 3, 2], 10, 5, True),
    ("sin elementos k=0", [], 10, 0, True),
    ("sin elementos k=3", [], 10, 3, True),
    ("un elemento que cabe", [7], 10, 1, True),
    ("un elemento que no cabe", [11], 10, 5, False),
    ("elemento del tamano exacto de C", [10], 10, 1, True),
    ("k=0 con elementos", [1], 10, 0, False),
    ("k negativo con elementos", [1], 10, -2, False),
    ("todos iguales caben exacto", [5, 5, 5, 5], 10, 2, True),
    ("todos iguales falta uno", [5, 5, 5, 5], 10, 1, False),
    ("tres de 6, k=2", [6, 6, 6], 10, 2, False),
    ("tres de 6, k=3", [6, 6, 6], 10, 3, True),
    ("ya ordenados exactos", [7, 3, 6, 4], 10, 2, True),
    ("orden inverso exactos", [4, 6, 3, 7], 10, 2, True),
    ("el total cabe pero no se reparte", [7, 7, 3, 3, 3, 3], 10, 2, False),
    ("el total cabe y se reparte", [7, 3, 7, 3], 10, 2, True),
    ("con repetidos, 3 recipientes", [4, 4, 4, 3, 3, 3, 2, 2, 2, 2], 10, 3, True),
    ("con repetidos, 2 recipientes", [4, 4, 4, 3, 3, 3, 2, 2, 2, 2], 10, 2, False),
    ("elemento mayor que C junto a otros", [3, 12, 4], 10, 3, False),
    ("contraejemplo de FFD, k=2", [4, 4, 3, 3, 3, 3], 10, 2, True),
    ("contraejemplo de FFD, k=1", [4, 4, 3, 3, 3, 3], 10, 1, False),
    ("capacidad 1, todos de 1", [1, 1, 1, 1], 1, 4, True),
    ("capacidad 1, un recipiente menos", [1, 1, 1, 1], 1, 3, False),
    ("dos grandes y muchos chicos", [9, 9, 1, 1, 1, 1, 1, 1, 1, 1], 10, 2, False),
    ("dos grandes y muchos chicos, k=3", [9, 9, 1, 1, 1, 1, 1, 1, 1, 1], 10, 3, True),
    ("ocho de 3 con C=10 -> 3 recipientes", [3, 3, 3, 3, 3, 3, 3, 3], 10, 3, True),
    ("ocho de 3 con C=10 -> no caben en 2", [3, 3, 3, 3, 3, 3, 3, 3], 10, 2, False),
    ("pares complementarios", [1, 9, 2, 8, 3, 7, 4, 6], 10, 4, True),
    ("pares complementarios, k=3", [1, 9, 2, 8, 3, 7, 4, 6], 10, 3, False),
]

@pytest.mark.parametrize("nombre, tamanos, C, k, esperado", casos)
@pytest.mark.parametrize("alg", [exhaustiva, backtracking, memoizacion, tabulacion],
                         ids=["exhaustiva", "backtracking", "memoizacion", "tabulacion"])
def test_casos_disenados_exactos(alg, nombre, tamanos, C, k, esperado):
    assert alg(list(tamanos), C, k) == esperado


# ---------------------------------------------------------------- 2. contra un metodo independiente
def referencia_minimo(tamanos, C):
    """Minimo de recipientes probando TODAS las asignaciones (independiente de las estrategias)."""
    n = len(tamanos)
    if n == 0:
        return 0
    for k in range(1, n + 1):
        for asignacion in product(range(k), repeat=n):
            carga = [0] * k
            for i in range(n):
                carga[asignacion[i]] += tamanos[i]
            if max(carga) <= C:
                return k
    return None                      # hay un elemento mayor que C

def referencia(tamanos, C, k):
    minimo = referencia_minimo(tamanos, C)
    return minimo is not None and minimo <= k

@pytest.mark.parametrize("semilla", range(10))
def test_exactos_contra_referencia(semilla):
    random.seed(1000 + semilla)
    for _ in range(40):
        n = random.randint(0, 6)
        C = random.randint(4, 14)
        tamanos = [random.randint(1, C + 1) for _ in range(n)]      # a veces uno no cabe
        k = random.randint(0, 5)
        esperado = referencia(tamanos, C, k)
        for alg in (exhaustiva, backtracking, memoizacion, tabulacion):
            assert alg(list(tamanos), C, k) == esperado, (alg.__name__, tamanos, C, k)

@pytest.mark.parametrize("semilla", range(10))
def test_minimo_recipientes_contra_referencia(semilla):
    random.seed(2000 + semilla)
    for _ in range(30):
        n = random.randint(1, 7)
        C = random.randint(5, 15)
        tamanos = [random.randint(1, C) for _ in range(n)]
        assert minimo_recipientes(tamanos, C) == referencia_minimo(tamanos, C)


# ---------------------------------------------------------------- 3. entre estrategias
@pytest.mark.parametrize("semilla", range(15))
def test_las_exactas_coinciden_entre_si(semilla):
    random.seed(3000 + semilla)
    for _ in range(20):
        n = random.randint(5, 11)
        C = random.randint(10, 40)
        tamanos = [random.randint(1, C) for _ in range(n)]
        opt = minimo_recipientes(tamanos, C)
        for k in range(max(0, opt - 2), opt + 3):
            respuestas = [backtracking(list(tamanos), C, k), memoizacion(list(tamanos), C, k),
                          tabulacion(list(tamanos), C, k)]
            assert respuestas == [opt <= k] * 3, (tamanos, C, k, opt)

@pytest.mark.parametrize("semilla", range(5))
def test_exhaustiva_coincide_en_instancias_pequenas(semilla):
    random.seed(4000 + semilla)
    for _ in range(15):
        n = random.randint(4, 8)
        C = random.randint(10, 30)
        tamanos = [random.randint(2, C) for _ in range(n)]
        opt = minimo_recipientes(tamanos, C)
        for k in (opt - 1, opt):
            assert exhaustiva(list(tamanos), C, k) == (opt <= k)


# ---------------------------------------------------------------- 4. propiedades
@pytest.mark.parametrize("semilla", range(10))
def test_monotonia_en_k(semilla):
    random.seed(5000 + semilla)
    for _ in range(20):
        n = random.randint(1, 10)
        C = random.randint(8, 30)
        tamanos = [random.randint(1, C) for _ in range(n)]
        anterior = False
        for k in range(0, n + 2):
            actual = tabulacion(list(tamanos), C, k)
            assert actual or not anterior            # si cabe con k-1, cabe con k
            anterior = actual
        assert anterior                              # con k >= n siempre cabe

@pytest.mark.parametrize("semilla", range(10))
def test_invarianza_al_orden(semilla):
    random.seed(6000 + semilla)
    for _ in range(20):
        n = random.randint(2, 10)
        C = random.randint(10, 30)
        tamanos = [random.randint(1, C) for _ in range(n)]
        mezclada = list(tamanos)
        random.shuffle(mezclada)
        opt = minimo_recipientes(tamanos, C)
        assert minimo_recipientes(mezclada, C) == opt
        for k in (opt - 1, opt):
            assert backtracking(list(mezclada), C, k) == (opt <= k)

@pytest.mark.parametrize("factor", [2, 3, 7])
def test_invarianza_al_cambio_de_escala(factor):
    random.seed(7000 + factor)
    for _ in range(30):
        n = random.randint(2, 10)
        C = random.randint(10, 30)
        tamanos = [random.randint(1, C) for _ in range(n)]
        escalados = [factor * s for s in tamanos]
        assert minimo_recipientes(escalados, factor * C) == minimo_recipientes(tamanos, C)

@pytest.mark.parametrize("semilla", range(10))
def test_agregar_y_quitar_elementos(semilla):
    random.seed(8000 + semilla)
    for _ in range(20):
        n = random.randint(2, 9)
        C = random.randint(10, 30)
        tamanos = [random.randint(1, C) for _ in range(n)]
        mas = tamanos + [random.randint(1, C)]
        assert minimo_recipientes(mas, C) >= minimo_recipientes(tamanos, C)       # agregar no ayuda
        assert minimo_recipientes(mas, C) <= minimo_recipientes(tamanos, C) + 1   # y cuesta a lo sumo uno
        assert minimo_recipientes(tamanos[:-1], C) <= minimo_recipientes(tamanos, C)

@pytest.mark.parametrize("semilla", range(10))
def test_cotas_del_optimo(semilla):
    random.seed(9000 + semilla)
    for _ in range(30):
        n = random.randint(1, 11)
        C = random.randint(10, 40)
        tamanos = [random.randint(1, C) for _ in range(n)]
        opt = minimo_recipientes(tamanos, C)
        assert ceil(sum(tamanos) / C) <= opt <= ffd(tamanos, C) <= n
        assert 9 * ffd(tamanos, C) <= 11 * opt + 6           # FFD <= 11/9 OPT + 6/9

@pytest.mark.parametrize("alg", [exhaustiva, backtracking, memoizacion, tabulacion, voraz],
                         ids=["exhaustiva", "backtracking", "memoizacion", "tabulacion", "voraz"])
def test_no_modifican_la_entrada(alg):
    lista = [6, 5, 4, 3, 2]
    alg(lista, 10, 2)
    assert lista == [6, 5, 4, 3, 2]


# ---------------------------------------------------------------- 5. el voraz
@pytest.mark.parametrize("semilla", range(15))
def test_voraz_nunca_dice_si_cuando_es_no(semilla):
    random.seed(10000 + semilla)
    for _ in range(30):
        n = random.randint(1, 11)
        C = random.randint(10, 40)
        tamanos = [random.randint(1, C) for _ in range(n)]
        opt = minimo_recipientes(tamanos, C)
        for k in range(max(0, opt - 2), opt + 3):
            if voraz(list(tamanos), C, k):
                assert opt <= k                          # un "si" del voraz siempre es correcto

def test_el_voraz_puede_equivocarse_diciendo_no():
    assert voraz([4, 4, 3, 3, 3, 3], 10, 2) is False         # FFD usa 3 recipientes
    assert tabulacion([4, 4, 3, 3, 3, 3], 10, 2) is True     # pero con 2 si caben
    assert ffd([4, 4, 3, 3, 3, 3], 10) == 3

def test_el_voraz_acierta_cuando_k_es_holgado():
    for n in range(1, 8):
        tamanos = [3] * n
        assert voraz(tamanos, 10, n) is True


# ---------------------------------------------------------------- Timer
def test_timer_error_si_se_para_sin_iniciar():
    with pytest.raises(TimerError):
        Timer().stop()

def test_timer_error_si_se_inicia_dos_veces():
    t = Timer(logger=None)
    t.start()
    with pytest.raises(TimerError):
        t.start()

def test_timer_guarda_la_ultima_duracion():
    t = Timer(logger=None)
    t.start()
    t.stop()
    assert t.last is not None and t.last >= 0
    with Timer(logger=None) as t2:
        pass
    assert t2.last >= 0