def validate_hex(value, length):
    value = value.strip().upper()

    if len(value) != length:
        raise ValueError(
            f"El valor debe tener {length} caracteres hexadecimales."
        )

    if not all(char in "0123456789ABCDEF" for char in value):
        raise ValueError("El valor contiene caracteres no válidos.")

    return value

def hex_to_matrix(value):
    value = validate_hex(value, 16)

    matrix = []

    for i in range(0, 16, 4):
        row = [int(char, 16) for char in value[i:i + 4]]
        matrix.append(row)

    return matrix

def matrix_to_hex(matrix):
    return "".join(
        f"{value:X}"
        for row in matrix
        for value in row
    )


def split_key(key):
    key = validate_hex(key, 24)

    rk = key[:16]
    ck = key[16:]

    return rk, ck


def get_control_bit(ck, round_number):
    ck = validate_hex(ck, 8)

    if not 0 <= round_number < 32:
        raise ValueError("La ronda debe estar entre 0 y 31.")

    binary_ck = format(int(ck, 16), "032b")

    return int(binary_ck[round_number])