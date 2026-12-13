"""Expansión de claves del algoritmo SFN."""

from constants import ROUNDS, S1_BOX, S2_BOX

from utils import (
    hex_to_matrix,
    matrix_to_hex,
    split_key,
    get_control_bit,
)

from operations import (
    add_round_key,
    add_constants,
    substitute,
    mix_columns,
    mix_rows,
    p_layer,
    mix_xors,
)

def expand_feistel(rk, i):
    """Genera la siguiente subclave mediante Feistel."""

    left, right = rk[:2], rk[2:]

    x = add_constants(left, i)

    x = substitute(x, S1_BOX)

    x = p_layer(x)

    x = mix_xors(x)

    x = substitute(x, S1_BOX)

    return add_round_key(x, right) + [
        row.copy() for row in left
    ]

def expand_sp(rk, i):
    """Genera la siguiente subclave mediante SP."""

    x = rk[2:] + rk[:2]

    x = add_constants(x, i)

    x = substitute(x, S2_BOX)

    x = mix_columns(x)

    x = mix_rows(x)

    return substitute(x, S2_BOX)


def key_expansion(key):
    """Genera las 33 subclaves y el historial de las 32 rondas."""

    rk_hex, ck = split_key(key)

    keys = [hex_to_matrix(rk_hex)]

    trace = []

    for i in range(ROUNDS):

        bit = get_control_bit(ck, i)

        current = keys[i]

        if bit == 0:
            structure = "Feistel"
            following = expand_feistel(current, i)

        else:
            structure = "SP"
            following = expand_sp(current, i)

        keys.append(following)

        trace.append((
            i,
            bit,
            structure,
            matrix_to_hex(current),
            matrix_to_hex(following),
        ))

    return keys, trace