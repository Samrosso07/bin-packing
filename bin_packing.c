/* Bin Packing (version de decision): cinco estrategias en C.
 * Uso:  ./bin_packing instancias.txt K n_max_exhaustiva
 * Entrada: primera linea = cantidad de instancias candidatas m;
 *          luego m lineas:  n C s1 s2 ... sn
 * Salida (CSV por stdout): idx,n,C,tipo,algoritmo,k,respuesta,tiempo_ms
 * (memoizacion y tabulacion solo se ejecutan para n <= 22; la exhaustiva para n <= n_max_exhaustiva.)
 * Para cada tamano n se conservan las primeras K instancias NO triviales
 * (las que cumplen suma <= (OPT-1)*C), igual que en Python. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _WIN32
#include <windows.h>
#endif

#define MAXN 32
#define N_MAX_DP 22   /* memoizacion y tabulacion solo hasta este n */

#ifdef _WIN32
static double ahora_ms(void) {                 /* Windows: contador de alta resolucion */
    LARGE_INTEGER f, c;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&c);
    return 1000.0 * (double)c.QuadPart / (double)f.QuadPart;
}
#else
static double ahora_ms(void) {                 /* Linux y macOS: reloj monotonico */
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000.0 + t.tv_nsec / 1.0e6;
}
#endif

/* ---------- 1. exhaustiva: prueba las k^n asignaciones ---------- */
int exhaustiva(int n, const int *s, int C, int k) {
    int i, b;
    for (i = 0; i < n; i++) if (s[i] > C) return 0;
    if (n == 0) return 1;
    if (k <= 0) return 0;
    int asg[MAXN];
    for (i = 0; i < n; i++) asg[i] = 0;
    while (1) {
        int carga[MAXN];
        for (b = 0; b < k; b++) carga[b] = 0;
        for (i = 0; i < n; i++) carga[asg[i]] += s[i];
        int cabe = 1;
        for (b = 0; b < k; b++) if (carga[b] > C) cabe = 0;
        if (cabe) return 1;
        /* siguiente asignacion (como un contador en base k) */
        i = n - 1;
        while (i >= 0 && asg[i] == k - 1) { asg[i] = 0; i--; }
        if (i < 0) return 0;
        asg[i]++;
    }
}

/* ---------- 2. backtracking con poda ---------- */
static int bt_n, bt_k, bt_orden[MAXN], bt_libre[MAXN];

static int bt_colocar(int i) {
    if (i == bt_n) return 1;
    int probados[MAXN], np = 0, b, j;
    for (b = 0; b < bt_k; b++) {
        if (bt_orden[i] <= bt_libre[b]) {
            int repetido = 0;
            for (j = 0; j < np; j++) if (probados[j] == bt_libre[b]) repetido = 1;
            if (!repetido) {
                probados[np++] = bt_libre[b];
                bt_libre[b] -= bt_orden[i];
                if (bt_colocar(i + 1)) return 1;
                bt_libre[b] += bt_orden[i];
            }
        }
    }
    return 0;
}

int backtracking(int n, const int *s, int C, int k) {
    int i, j, suma = 0;
    for (i = 0; i < n; i++) { if (s[i] > C) return 0; suma += s[i]; }
    if (n == 0) return 1;
    if (k <= 0 || suma > k * C) return 0;
    for (i = 0; i < n; i++) bt_orden[i] = s[i];
    for (i = 1; i < n; i++) {               /* ordenar de mayor a menor */
        int x = bt_orden[i];
        j = i - 1;
        while (j >= 0 && bt_orden[j] < x) { bt_orden[j + 1] = bt_orden[j]; j--; }
        bt_orden[j + 1] = x;
    }
    bt_n = n; bt_k = k;
    for (i = 0; i < k && i < MAXN; i++) bt_libre[i] = C;
    return bt_colocar(0);
}

/* ---------- codigo (recipientes, lleno) = recipientes*(C+1) + lleno ---------- */
static int agregar(int codigo, int s, int C) {
    int bins = codigo / (C + 1), lleno = codigo % (C + 1);
    if (lleno + s <= C) return codigo + s;
    return (bins + 1) * (C + 1) + s;
}

/* ---------- 3. memorizacion (top-down) ---------- */
static int *memo_tab, memo_n, memo_C;
static const int *memo_s;

static int memo_mejor(int mascara) {
    if (memo_tab[mascara] >= 0) return memo_tab[mascara];
    int i, resultado = -1;
    for (i = 0; i < memo_n; i++) {
        if ((mascara >> i) & 1) {
            int c = agregar(memo_mejor(mascara - (1 << i)), memo_s[i], memo_C);
            if (resultado < 0 || c < resultado) resultado = c;
        }
    }
    memo_tab[mascara] = resultado;
    return resultado;
}

int memoizacion(int n, const int *s, int C, int k) {
    int i;
    for (i = 0; i < n; i++) if (s[i] > C) return 0;
    if (n == 0) return 1;
    int tam = 1 << n;
    memo_tab = (int *)malloc(sizeof(int) * tam);
    for (i = 0; i < tam; i++) memo_tab[i] = -1;
    memo_tab[0] = C + 1;
    memo_n = n; memo_C = C; memo_s = s;
    int r = memo_mejor(tam - 1) / (C + 1) <= k;
    free(memo_tab);
    return r;
}

/* ---------- 4. tabulacion (bottom-up) ---------- */
int minimo_recipientes(int n, const int *s, int C) {
    int i, mascara, tam = 1 << n;
    int *dp = (int *)malloc(sizeof(int) * tam);
    dp[0] = C + 1;
    for (mascara = 1; mascara < tam; mascara++) {
        int mejor = -1;
        for (i = 0; i < n; i++) {
            if ((mascara >> i) & 1) {
                int c = agregar(dp[mascara - (1 << i)], s[i], C);
                if (mejor < 0 || c < mejor) mejor = c;
            }
        }
        dp[mascara] = mejor;
    }
    int r = dp[tam - 1] / (C + 1);
    free(dp);
    return r;
}

int tabulacion(int n, const int *s, int C, int k) {
    int i;
    for (i = 0; i < n; i++) if (s[i] > C) return 0;
    if (n == 0) return 1;
    return minimo_recipientes(n, s, C) <= k;
}

/* ---------- 5. voraz: First Fit Decreasing ---------- */
int ffd(int n, const int *s, int C) {
    int orden[MAXN], libre[MAXN], nb = 0, i, j, b;
    for (i = 0; i < n; i++) orden[i] = s[i];
    for (i = 1; i < n; i++) {
        int x = orden[i];
        j = i - 1;
        while (j >= 0 && orden[j] < x) { orden[j + 1] = orden[j]; j--; }
        orden[j + 1] = x;
    }
    for (i = 0; i < n; i++) {
        int colocado = 0;
        for (b = 0; b < nb && !colocado; b++)
            if (libre[b] >= orden[i]) { libre[b] -= orden[i]; colocado = 1; }
        if (!colocado) libre[nb++] = C - orden[i];
    }
    return nb;
}

int voraz(int n, const int *s, int C, int k) {
    int i;
    for (i = 0; i < n; i++) if (s[i] > C) return 0;
    return ffd(n, s, C) <= k;
}

typedef int (*Algoritmo)(int, const int *, int, int);

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "uso: %s instancias.txt K n_max_exhaustiva\n", argv[0]); return 1; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { fprintf(stderr, "no se pudo abrir %s\n", argv[1]); return 1; }
    int K = atoi(argv[2]), n_max_exh = atoi(argv[3]);
    int m, idx;
    if (fscanf(f, "%d", &m) != 1) return 1;
    const char *nombres[5] = {"exhaustiva", "backtracking", "memoizacion", "tabulacion", "voraz"};
    Algoritmo algs[5] = {exhaustiva, backtracking, memoizacion, tabulacion, voraz};
    int guardadas[MAXN + 1];
    memset(guardadas, 0, sizeof(guardadas));
    printf("idx,n,C,tipo,algoritmo,k,respuesta,tiempo_ms\n");
    for (idx = 0; idx < m; idx++) {
        int n, C, s[MAXN], i, suma = 0;
        if (fscanf(f, "%d %d", &n, &C) != 2) break;
        for (i = 0; i < n; i++) { if (fscanf(f, "%d", &s[i]) != 1) return 1; suma += s[i]; }
        if (guardadas[n] >= K) continue;
        int opt;                                         /* OPT: no se cronometra */
        if (n <= N_MAX_DP) opt = minimo_recipientes(n, s, C);
        else {                                           /* n grande: la tabla no cabe en memoria */
            opt = (suma + C - 1) / C;
            while (!backtracking(n, s, C, opt)) opt++;
        }
        if (suma > (opt - 1) * C) continue;              /* "no" trivial: se descarta */
        guardadas[n]++;
        int t, a;
        for (t = 0; t < 2; t++) {
            int k = (t == 0) ? opt : opt - 1;
            for (a = 0; a < 5; a++) {
                if (a == 0 && n > n_max_exh) continue;
                if ((a == 2 || a == 3) && n > N_MAX_DP) continue;   /* 2^n estados no caben */
                double t0 = ahora_ms();
                int r = algs[a](n, s, C, k);
                double dt = ahora_ms() - t0;
                printf("%d,%d,%d,%s,%s,%d,%d,%.6f\n", idx, n, C, t == 0 ? "si" : "no", nombres[a], k, r, dt);
            }
        }
        fflush(stdout);
    }
    fclose(f);
    return 0;
}
