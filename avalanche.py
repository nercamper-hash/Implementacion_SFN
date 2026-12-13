"""Experimentos del efecto avalancha en SFN."""

from statistics import mean

from sfn import encrypt
from utils import validate_hex
from constants import BLOCK_SIZE

def hamming_distance(value_a, value_b):
    """Calcula el número de bits diferentes entre dos bloques."""

    value_a = validate_hex(value_a, 16)
    value_b = validate_hex(value_b, 16)

    difference = int(value_a, 16) ^ int(value_b, 16)

    return bin(difference).count("1")

def flip_bit(plaintext, bit_position):
    """Invierte un bit del texto plano."""

    plaintext = validate_hex(plaintext, 16)

    if not 0 <= bit_position < BLOCK_SIZE:
        raise ValueError("La posición debe estar entre 0 y 63.")

    value = int(plaintext, 16)

    mask = 1 << (BLOCK_SIZE - 1 - bit_position)

    modified = value ^ mask

    return f"{modified:016X}"



def avalanche_test(plaintext, key, bit_position):
    """Analiza el efecto avalancha modificando un único bit."""

    plaintext = validate_hex(plaintext, 16)
    key = validate_hex(key, 24)

    modified_plaintext = flip_bit(plaintext, bit_position)

    original_ciphertext, _ = encrypt(plaintext, key)

    modified_ciphertext, _ = encrypt(modified_plaintext, key)

    changed_bits = hamming_distance(
        original_ciphertext,
        modified_ciphertext
    )

    percentage = changed_bits / BLOCK_SIZE * 100

    original_binary = f"{int(original_ciphertext, 16):064b}"
    modified_binary = f"{int(modified_ciphertext, 16):064b}"

    differences = [
        a != b
        for a, b in zip(original_binary, modified_binary)
    ]

    return {
        "original_plaintext": plaintext,
        "modified_plaintext": modified_plaintext,
        "original_ciphertext": original_ciphertext,
        "modified_ciphertext": modified_ciphertext,
        "original_binary": original_binary,
        "modified_binary": modified_binary,
        "bit_position": bit_position,
        "changed_bits": changed_bits,
        "percentage": percentage,
        "differences": differences,
    }


def full_avalanche_test(plaintext, key):
    """Analiza el efecto avalancha para los 64 bits de entrada."""

    plaintext = validate_hex(plaintext, 16)
    key = validate_hex(key, 24)

    original_ciphertext, _ = encrypt(plaintext, key)

    results = []

    for bit_position in range(BLOCK_SIZE):

        modified_plaintext = flip_bit(
            plaintext,
            bit_position
        )

        modified_ciphertext, _ = encrypt(
            modified_plaintext,
            key
        )

        changed_bits = hamming_distance(
            original_ciphertext,
            modified_ciphertext
        )

        percentage = changed_bits / BLOCK_SIZE * 100

        results.append({
            "bit_position": bit_position,
            "changed_bits": changed_bits,
            "percentage": percentage,
        })

    changes = [
        result["changed_bits"]
        for result in results
    ]

    return {
        "total_experiments": BLOCK_SIZE,
        "minimum": min(changes),
        "maximum": max(changes),
        "average": mean(changes),
        "average_percentage": mean(changes) / BLOCK_SIZE * 100,
        "results": results,
    }

if __name__ == "__main__":

    plaintext = "0000000000000000"
    key = "000000000000000000000000"

    print("=" * 60)
    print("       EXPERIMENTO DEL EFECTO AVALANCHA")
    print("=" * 60)

    result = avalanche_test(plaintext, key, 63)

    print("\n--- EXPERIMENTO INDIVIDUAL ---\n")

    print("Texto original:", result["original_plaintext"])
    print("Texto modificado:", result["modified_plaintext"])

    print("\nCifrado original:", result["original_ciphertext"])
    print("Cifrado modificado:", result["modified_ciphertext"])

    print("\nBits modificados:", result["changed_bits"])
    print(f"Porcentaje: {result['percentage']:.2f}%")

    print("\n--- EXPERIMENTO COMPLETO ---\n")

    full_result = full_avalanche_test(plaintext, key)

    print("Experimentos:", full_result["total_experiments"])
    print("Mínimo:", full_result["minimum"])
    print("Máximo:", full_result["maximum"])
    print(f"Media: {full_result['average']:.2f}")

    print(
        f"Porcentaje medio: "
        f"{full_result['average_percentage']:.2f}%"
    )

    print("=" * 60)