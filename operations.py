from constants import (
    ROUND_CONSTANTS,
    M_MATRIX,
    IRREDUCIBLE_POLYNOMIAL,
    P_LAYER,
)

def add_round_key(state, round_key):
    """Combina el estado con la subclave mediante XOR."""

    if len(state) != len(round_key) or any(
        len(row) != len(key_row)
        for row, key_row in zip(state, round_key)
    ):
        raise ValueError("Las matrices deben tener las mismas dimensiones.")

    result = []

    for i in range(len(state)):
        row = []

        for j in range(len(state[i])):
            value = state[i][j] ^ round_key[i][j]
            row.append(value)

        result.append(row)

    return result


def add_constants(state, round_number):
    """Incorpora la constante de ronda en los primeros 8 bits."""

    if not 0 <= round_number < len(ROUND_CONSTANTS):
        raise ValueError("La ronda debe estar entre 0 y 31.")

    result = [row.copy() for row in state]

    constant = ROUND_CONSTANTS[round_number]

    result[0][0] ^= (constant >> 4) & 0xF
    result[0][1] ^= constant & 0xF

    return result


def substitute(state, s_box):
    """Aplica una caja de sustitución a cada elemento del estado."""

    result = []

    for row in state:
        new_row = []

        for value in row:
            new_row.append(s_box[value])

        result.append(new_row)

    return result


def gf_multiply(a, b):
    """Multiplica dos elementos del cuerpo finito GF(2^4)."""

    if not (0 <= a <= 15 and 0 <= b <= 15):
        raise ValueError("Los valores deben estar entre 0 y 15.")

    result = 0

    for _ in range(4):

        if b & 1:
            result ^= a

        a <<= 1

        if a & 0x10:
            a ^= IRREDUCIBLE_POLYNOMIAL

        b >>= 1

    return result


def matrix_multiply(matrix_a, matrix_b):
    """Multiplica dos matrices de 4x4 en GF(2^4)."""

    result = [[0 for _ in range(4)] for _ in range(4)]

    for i in range(4):
        for j in range(4):
            for k in range(4):
                result[i][j] ^= gf_multiply(
                    matrix_a[i][k],
                    matrix_b[k][j]
                )

    return result


def mix_columns(state):
    """Mezcla las columnas del estado mediante la matriz M."""

    return matrix_multiply(M_MATRIX, state)


def mix_rows(state):
    """Mezcla las filas del estado mediante la matriz M."""

    return matrix_multiply(state, M_MATRIX)

def p_layer(state):
    """Permuta los 32 bits de la estructura Feistel."""

    if len(state) != 2 or any(len(row) != 4 for row in state):
        raise ValueError("Se necesita una matriz de 2x4.")

    bits = "".join(
        f"{value:04b}"
        for row in state
        for value in row
    )

    binary_result = "".join(
        bits[j] for j in P_LAYER
    )

    values = [
        int(binary_result[i:i + 4], 2)
        for i in range(0, 32, 4)
    ]

    return [values[:4], values[4:]]


def mix_xors(state):
    """Mezcla los ocho nibbles mediante operaciones XOR."""

    if len(state) != 2 or any(len(row) != 4 for row in state):
        raise ValueError("Se necesita una matriz de 2x4.")

    # Numeración desde el nibble menos significativo
    x = [value for row in state for value in row][::-1]

    y = [0] * 8

    y[0] = x[1] ^ x[2] ^ x[3] ^ x[4] ^ x[5] ^ x[6]

    y[1] = x[0] ^ x[2] ^ x[3] ^ x[5] ^ x[6] ^ x[7]

    y[2] = x[0] ^ x[1] ^ x[3] ^ x[4] ^ x[6] ^ x[7]

    y[3] = x[0] ^ x[1] ^ x[2] ^ x[4] ^ x[5] ^ x[7]

    y[4] = x[0] ^ x[1] ^ x[3] ^ x[4] ^ x[5]

    y[5] = x[0] ^ x[1] ^ x[2] ^ x[5] ^ x[6]

    y[6] = x[1] ^ x[2] ^ x[3] ^ x[6] ^ x[7]

    y[7] = x[0] ^ x[2] ^ x[3] ^ x[4] ^ x[7]

    # Recuperar el orden original de representación
    y.reverse()

    return [y[:4], y[4:]]

 