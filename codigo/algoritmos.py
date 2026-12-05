"""Las cinco estrategias de Bin Packing (version de decision) y el Timer.
Extraido del notebook proyecto_bin_packing.ipynb."""


import time
from contextlib import ContextDecorator

class TimerError(Exception):
    """Se usa el Timer de forma incorrecta."""

class Timer(ContextDecorator):
    def __init__(self, name=None, logger=print):
        self.name = name
        self.logger = logger          # logger=None -> no imprime nada
        self.last = None              # duracion de la ultima medicion (segundos)
        self._inicio = None

    def start(self):
        if self._inicio is not None:
            raise TimerError("El Timer ya esta corriendo. Usa stop() antes de start().")
        self._inicio = time.perf_counter()

    def stop(self):
        if self._inicio is None:
            raise TimerError("El Timer no esta corriendo. Usa start() primero.")
        self.last = time.perf_counter() - self._inicio
        self._inicio = None
        if self.logger is not None:
            nombre = self.name if self.name else "Timer"
            self.logger(nombre + ": " + str(round(self.last * 1000, 6)) + " ms")
        return self.last

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, tipo, valor, traza):
        self.stop()


from itertools import product

def exhaustiva(tamanos, C, k):
    n = len(tamanos)
    for s in tamanos:
        if s > C:
            return False
    if n == 0:
        return True
    if k <= 0:
        return False
    for asignacion in product(range(k), repeat=n):      # asignacion[i] = recipiente del elemento i
        carga = [0] * k
        for i in range(n):
            carga[asignacion[i]] = carga[asignacion[i]] + tamanos[i]
        cabe = True
        for b in range(k):
            if carga[b] > C:
                cabe = False
        if cabe:
            return True
    return False


def backtracking(tamanos, C, k):
    n = len(tamanos)
    for s in tamanos:
        if s > C:
            return False
    if n == 0:
        return True
    if k <= 0 or sum(tamanos) > k * C:                  # poda por suma total
        return False
    orden = sorted(tamanos, reverse=True)               # los mas grandes primero
    libre = [C] * k                                     # espacio libre de cada recipiente

    def colocar(i):
        if i == n:                                      # todos los elementos colocados
            return True
        probados = []                                   # espacios libres ya probados con este elemento
        for b in range(k):
            if orden[i] <= libre[b] and libre[b] not in probados:    # poda por capacidad y simetria
                probados.append(libre[b])
                libre[b] = libre[b] - orden[i]          # lo colocamos
                if colocar(i + 1):
                    return True
                libre[b] = libre[b] + orden[i]          # retrocedemos
        return False

    return colocar(0)


def agregar(codigo, s, C):
    """Agrega un elemento de tamano s a la solucion codificada como recipientes*(C+1)+lleno."""
    lleno = codigo % (C + 1)
    recipientes = codigo // (C + 1)
    if lleno + s <= C:
        return codigo + s                          # cabe en el ultimo recipiente
    return (recipientes + 1) * (C + 1) + s         # abrimos un recipiente nuevo


def memoizacion(tamanos, C, k):
    n = len(tamanos)
    for s in tamanos:
        if s > C:
            return False
    if n == 0:
        return True
    memo = {0: C + 1}                              # conjunto vacio: 1 recipiente, 0 lleno

    def mejor(mascara):
        if mascara in memo:                        # ya lo calculamos
            return memo[mascara]
        resultado = None
        for i in range(n):
            if (mascara >> i) % 2 == 1:            # el elemento i esta en el conjunto
                candidato = agregar(mejor(mascara - 2 ** i), tamanos[i], C)
                if resultado is None or candidato < resultado:
                    resultado = candidato
        memo[mascara] = resultado
        return resultado

    return mejor(2 ** n - 1) // (C + 1) <= k


def tabulacion(tamanos, C, k):
    n = len(tamanos)
    for s in tamanos:
        if s > C:
            return False
    if n == 0:
        return True
    dp = [0] * (2 ** n)
    dp[0] = C + 1                                  # conjunto vacio
    for mascara in range(1, 2 ** n):               # de los subconjuntos chicos a los grandes
        mejor = None
        for i in range(n):
            if (mascara >> i) % 2 == 1:
                candidato = agregar(dp[mascara - 2 ** i], tamanos[i], C)
                if mejor is None or candidato < mejor:
                    mejor = candidato
        dp[mascara] = mejor
    return dp[2 ** n - 1] // (C + 1) <= k


def minimo_recipientes(tamanos, C):
    """Menor cantidad de recipientes (el OPT). Es la misma tabla de la tabulacion."""
    n = len(tamanos)
    dp = [0] * (2 ** n)
    dp[0] = C + 1
    for mascara in range(1, 2 ** n):
        mejor = None
        for i in range(n):
            if (mascara >> i) % 2 == 1:
                candidato = agregar(dp[mascara - 2 ** i], tamanos[i], C)
                if mejor is None or candidato < mejor:
                    mejor = candidato
        dp[mascara] = mejor
    return dp[2 ** n - 1] // (C + 1)


def ffd(tamanos, C):
    """Cantidad de recipientes que usa First Fit Decreasing."""
    libre = []                                     # espacio libre de cada recipiente abierto
    for s in sorted(tamanos, reverse=True):
        colocado = False
        for b in range(len(libre)):
            if not colocado and libre[b] >= s:
                libre[b] = libre[b] - s
                colocado = True
        if not colocado:
            libre.append(C - s)
    return len(libre)


def voraz(tamanos, C, k):
    for s in tamanos:
        if s > C:
            return False
    return ffd(tamanos, C) <= k


ALGORITMOS = [("exhaustiva", exhaustiva), ("backtracking", backtracking),
              ("memoizacion", memoizacion), ("tabulacion", tabulacion), ("voraz", voraz)]
EXACTOS = ["exhaustiva", "backtracking", "memoizacion", "tabulacion"]
