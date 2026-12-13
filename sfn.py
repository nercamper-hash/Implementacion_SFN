"""Implementación del algoritmo de cifrado SFN."""

from constants import S1_BOX, S2_BOX

from utils import hex_to_matrix, matrix_to_hex

from key_expansion import key_expansion

from operations import (
    add_round_key,
    substitute,
    mix_columns,
    mix_rows,
    p_layer,
    mix_xors,
)

def encrypt_sp(state, rk):
    """Ejecuta una ronda de cifrado SP."""

    x = state[2:] + state[:2]

    x = add_round_key(x, rk)

    x = substitute(x, S1_BOX)

    x = mix_columns(x)

    x = mix_rows(x)

    return substitute(x, S1_BOX)

def encrypt_feistel(state, rk):
    """Ejecuta una ronda de cifrado Feistel."""

    left, right = state[:2], state[2:]

    x = add_round_key(left, rk[:2])

    x = substitute(x, S2_BOX)

    x = p_layer(x)

    x = mix_xors(x)

    x = substitute(x, S2_BOX)

    return add_round_key(x, right) + [
        row.copy() for row in left
    ]


def encrypt(plaintext, key):
    """Cifra un bloque de 64 bits utilizando SFN."""

    state = hex_to_matrix(plaintext)

    keys, expansion = key_expansion(key)

    trace = []

    for i, bit, _, _, _ in expansion:

        before = matrix_to_hex(state)

        if bit == 0:
            structure = "SP"
            state = encrypt_sp(state, keys[i])

        else:
            structure = "Feistel"
            state = encrypt_feistel(state, keys[i])

        trace.append((
            i,
            bit,
            structure,
            before,
            matrix_to_hex(state),
        ))

    state = add_round_key(
        state[2:] + state[:2],
        keys[-1]
    )

    return matrix_to_hex(state), trace