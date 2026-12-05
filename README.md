# Bin Packing: proyecto final

Análisis y Diseño de Algoritmos. Cinco estrategias (exhaustiva, backtracking con poda, memorización, tabulación y voraz FFD) para la versión de decisión del Bin Packing, en Python y en C, comparadas por tiempo de ejecución (ms) en tres equipos (dos laptops y una máquina virtual en la nube).

## Contenido
- `proyecto_bin_packing.ipynb`: estrategias, pruebas, experimento (Python y C) y figuras.
- `bin_packing.c`: las cinco estrategias en C (el notebook lo escribe y lo compila).
- `codigo/algoritmos.py`, `codigo/test_algoritmos.py`: Timer, estrategias en Python y pruebas (pytest).
- `instancias.txt`: instancias del experimento (semilla 2026).
- `resultados_*_samuel_laptop.*`: datos del Laptop 1 (Intel Core i5-7200U, Python 3.11.9, gcc 15.2.0).
- `resultados_*_jacob_laptop.*`: datos del Laptop 2 (AMD Ryzen 5 3500U, Python 3.13.17, gcc 16.2.0).
- `resultados_*_nube.*`: datos de la nube (máquina virtual Linux, Intel Xeon @ 2,30 GHz, Python 3.13.18, gcc 13.3.0).
- `figuras/`: figuras del informe.
- `informe_bin_packing.pdf` y `.tex`: informe final.

## Repetir el experimento (Windows)
1. Instalar Python 3.11+ (marcar "Add Python to PATH").
2. Instalar gcc (MSYS2: `pacman -S mingw-w64-ucrt-x86_64-gcc` y agregar `C:\msys64\ucrt64\bin` al PATH). Comprobar con `gcc --version`.
3. `pip install jupyter matplotlib pytest ipytest`
4. `jupyter notebook` y abrir `proyecto_bin_packing.ipynb`.
5. En la celda de instancias cambiar `EQUIPO = "equipo1"` por un nombre propio (sin espacios).
6. Kernel -> Restart & Run All (4 a 10 minutos). Cerrar otros programas y conectar el cargador.

Solo las pruebas: `cd codigo` y `python -m pytest -q`.

La huella MD5 de `instancias.txt` (fines de línea normalizados a LF) es `cd016f4a21a040a8d151b84a0127af3e`.
