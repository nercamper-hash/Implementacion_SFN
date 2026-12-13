from sfn import encrypt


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
    passed = 0

    print("=" * 60)
    print("       VALIDACIÓN DEL CIFRADO SFN")
    print("=" * 60)

    for number, (plaintext, key, expected) in enumerate(
        TEST_VECTORS, start=1
    ):
        ciphertext, trace = encrypt(plaintext, key)

        print(f"\nVECTOR DE PRUEBA {number}")
        print("-" * 60)

        print(f"Texto plano:    {plaintext}")
        print(f"Clave:          {key}")
        print(f"Esperado:       {expected}")
        print(f"Obtenido:       {ciphertext}")

        if ciphertext == expected:
            print("Resultado: CORRECTO")
            passed += 1
        else:
            print("Resultado: INCORRECTO")

        print(f"Rondas ejecutadas: {len(trace)}")

    print("\n" + "=" * 60)
    print(f"Vectores superados: {passed}/{len(TEST_VECTORS)}")
    print("=" * 60)


if __name__ == "__main__":
    main()