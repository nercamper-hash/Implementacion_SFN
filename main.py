from sfn import encrypt, decrypt


TEST_VECTORS = [
    (
        "0000000000000000",
        "000000000000000000000000",
        "308D4520E35AE7B2",
    ),
    (
        "0000000000000000",
        "0000000000000000FFFFFFFF",
        "220AAED8D79A2BA0",
    ),
    (
        "0000000000000000",
        "FFFFFFFFFFFFFFFF00000000",
        "BB4F0883F2D42D10",
    ),
    (
        "FFFFFFFFFFFFFFFF",
        "0000000000000000FFFFFFFF",
        "6311D73342E7CABF",
    ),
    (
        "673605E0856A91FB",
        "169529ACFD59B08BF85A2130",
        "CE2844159C1EE46F",
    ),
]


def main():
    encryption_passed = 0
    decryption_passed = 0

    print("=" * 60)
    print("       VALIDACIÓN DEL ALGORITMO SFN")
    print("=" * 60)

    for number, (plaintext, key, expected) in enumerate(
        TEST_VECTORS, start=1
    ):
        ciphertext, _ = encrypt(plaintext, key)

        recovered, _ = decrypt(expected, key)

        print(f"\nVECTOR DE PRUEBA {number}")
        print("-" * 60)

        print(f"Texto plano:       {plaintext}")
        print(f"Clave:             {key}")
        print(f"Cifrado esperado:  {expected}")
        print(f"Cifrado obtenido:  {ciphertext}")
        print(f"Texto recuperado:  {recovered}")

        if ciphertext == expected:
            print("Cifrado: CORRECTO")
            encryption_passed += 1
        else:
            print("Cifrado: INCORRECTO")

        if recovered == plaintext:
            print("Descifrado: CORRECTO")
            decryption_passed += 1
        else:
            print("Descifrado: INCORRECTO")

    print("\n" + "=" * 60)
    print("RESUMEN DE RESULTADOS")
    print("=" * 60)

    print(
        f"Cifrado: {encryption_passed}/{len(TEST_VECTORS)}"
    )

    print(
        f"Descifrado: {decryption_passed}/{len(TEST_VECTORS)}"
    )

    print("=" * 60)


if __name__ == "__main__":
    main()