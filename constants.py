# S1-box - Tabla 1 del artículo
S1_BOX = (
    0xC, 0xA, 0xD, 0x3,
    0xE, 0xB, 0xF, 0x7,
    0x8, 0x9, 0x1, 0x5,
    0x0, 0x2, 0x4, 0x6,
)

# S2-box - Tabla 3 del artículo
S2_BOX = (
    0xB, 0xF, 0x3, 0x2,
    0xA, 0xC, 0x9, 0x1,
    0x6, 0x7, 0x8, 0x0,
    0xE, 0x5, 0xD, 0x4,
)

# Permutación P - Tabla 2 del artículo
P_LAYER = (
    9, 28, 7, 13, 8, 12, 29, 6,
    0, 2, 17, 23, 30, 24, 18, 11,
    31, 4, 15, 19, 5, 1, 25, 27,
    3, 10, 22, 21, 26, 16, 20, 14,
)

# Matriz de difusión para MixColumns y MixRows
M_MATRIX = (
    (1, 2, 6, 4),
    (2, 1, 4, 6),
    (6, 4, 1, 2),
    (4, 6, 2, 1),
)

# Constantes de ronda - Tabla 4 del artículo
ROUND_CONSTANTS = tuple(range(32))

# Parámetros generales de SFN
BLOCK_SIZE = 64
KEY_SIZE = 96
ROUNDS = 32
ROUND_KEY_SIZE = 64
CONTROL_KEY_SIZE = 32

# Polinomio irreducible de GF(2^4): x^4 + x + 1
IRREDUCIBLE_POLYNOMIAL = 0x13

P_LAYER = (
    9, 28, 7, 13, 8, 12, 29, 6,
    0, 2, 17, 23, 30, 24, 18, 11,
    31, 4, 15, 19, 5, 1, 25, 27,
    3, 10, 22, 21, 26, 16, 20, 14,
)