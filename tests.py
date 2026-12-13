import unittest
from operations import (
    add_round_key,
    add_constants,
    substitute,
    gf_multiply,
    matrix_multiply,
    mix_columns,
    mix_rows,
    p_layer,
    mix_xors,
)
from utils import hex_to_matrix, matrix_to_hex

from key_expansion import (
    expand_feistel,
    expand_sp,
    key_expansion,
)

from sfn import (
    encrypt,
    decrypt,
    encrypt_sp,
    decrypt_sp,
    encrypt_feistel,
    decrypt_feistel,
)

from avalanche import (
    flip_bit,
    hamming_distance,
    avalanche_test,
    full_avalanche_test,
)

from main import TEST_VECTORS

from constants import (
    S1_BOX,
    S2_BOX,
    P_LAYER,
    M_MATRIX,
    ROUND_CONSTANTS,
)


class TestConstants(unittest.TestCase):

    def test_s1_box(self):
        self.assertEqual(len(S1_BOX), 16)
        self.assertEqual(sorted(S1_BOX), list(range(16)))

    def test_s2_box(self):
        self.assertEqual(len(S2_BOX), 16)
        self.assertEqual(sorted(S2_BOX), list(range(16)))

    def test_s1_involutive(self):
        for i in range(16):
            self.assertEqual(S1_BOX[S1_BOX[i]], i)

    def test_permutation(self):
        self.assertEqual(len(P_LAYER), 32)
        self.assertEqual(sorted(P_LAYER), list(range(32)))

    def test_matrix_dimensions(self):
        self.assertEqual(len(M_MATRIX), 4)

        for row in M_MATRIX:
            self.assertEqual(len(row), 4)

    def test_round_constants(self):
        self.assertEqual(ROUND_CONSTANTS, tuple(range(32)))

class TestBasicOperations(unittest.TestCase):

    def test_add_round_key(self):
        state = hex_to_matrix("123456789ABCDEF0")
        key = hex_to_matrix("FFFFFFFFFFFFFFFF")

        result = add_round_key(state, key)

        self.assertEqual(matrix_to_hex(result), "EDCBA9876543210F")

    def test_add_round_key_involutive(self):
        state = hex_to_matrix("123456789ABCDEF0")
        key = hex_to_matrix("ABCDEF1234567890")

        encrypted = add_round_key(state, key)
        decrypted = add_round_key(encrypted, key)

        self.assertEqual(decrypted, state)

    def test_add_round_key_32_bits(self):
        state = [[1, 2, 3, 4], [5, 6, 7, 8]]
        key = [[15, 15, 15, 15], [15, 15, 15, 15]]

        result = add_round_key(state, key)

        self.assertEqual(result, [[14, 13, 12, 11], [10, 9, 8, 7]])

    def test_add_constants(self):
        state = hex_to_matrix("0000000000000000")

        result = add_constants(state, 23)

        self.assertEqual(matrix_to_hex(result), "1700000000000000")

    def test_add_constants_round_zero(self):
        state = hex_to_matrix("123456789ABCDEF0")

        result = add_constants(state, 0)

        self.assertEqual(result, state)

    def test_add_constants_invalid_round(self):
        state = hex_to_matrix("0000000000000000")

        with self.assertRaises(ValueError):
            add_constants(state, 32)

    def test_substitute_s1(self):
        state = hex_to_matrix("0123456789ABCDEF")

        result = substitute(state, S1_BOX)

        self.assertEqual(matrix_to_hex(result), "CAD3EBF789150246")

    def test_substitute_s2(self):
        state = hex_to_matrix("0123456789ABCDEF")

        result = substitute(state, S2_BOX)

        self.assertEqual(matrix_to_hex(result), "BF32AC916780E5D4")

    def test_substitute_s1_involutive(self):
        state = hex_to_matrix("169529ACFD59B08B")

        first = substitute(state, S1_BOX)
        second = substitute(first, S1_BOX)

        self.assertEqual(second, state)

    def test_original_state_not_modified(self):
        state = hex_to_matrix("123456789ABCDEF0")

        add_constants(state, 31)
        substitute(state, S1_BOX)
        add_round_key(state, hex_to_matrix("FFFFFFFFFFFFFFFF"))

        self.assertEqual(matrix_to_hex(state), "123456789ABCDEF0")


class TestDiffusionOperations(unittest.TestCase):

    def test_gf_multiply_zero(self):
        for i in range(16):
            self.assertEqual(gf_multiply(i, 0), 0)

    def test_gf_multiply_one(self):
        for i in range(16):
            self.assertEqual(gf_multiply(i, 1), i)

    def test_gf_multiply_reduction(self):
        self.assertEqual(gf_multiply(8, 2), 3)

    def test_gf_multiply_commutative(self):
        for a in range(16):
            for b in range(16):
                self.assertEqual(
                    gf_multiply(a, b),
                    gf_multiply(b, a)
                )

    def test_gf_multiply_invalid_values(self):
        with self.assertRaises(ValueError):
            gf_multiply(16, 2)

    def test_matrix_involutive(self):
        identity = [
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ]

        result = matrix_multiply(M_MATRIX, M_MATRIX)

        self.assertEqual(result, identity)

    def test_mix_columns(self):
        state = hex_to_matrix("169529ACFD59B08B")

        result = mix_columns(state)

        self.assertEqual(
            matrix_to_hex(result),
            "BF57649B48B4E193"
        )

    def test_mix_rows(self):
        state = hex_to_matrix("169529ACFD59B08B")

        result = mix_rows(state)

        self.assertEqual(
            matrix_to_hex(result),
            "9BE7FDF094124C22"
        )

    def test_mix_columns_and_rows(self):
        state = hex_to_matrix("169529ACFD59B08B")

        result = mix_rows(mix_columns(state))

        self.assertEqual(
            matrix_to_hex(result),
            "4CD3758AB1E73699"
        )

    def test_mix_columns_involutive(self):
        state = hex_to_matrix("169529ACFD59B08B")

        result = mix_columns(mix_columns(state))

        self.assertEqual(result, state)

    def test_mix_rows_involutive(self):
        state = hex_to_matrix("169529ACFD59B08B")

        result = mix_rows(mix_rows(state))

        self.assertEqual(result, state)

class TestFeistelOperations(unittest.TestCase):

    def test_p_layer(self):
        state = [[1, 6, 9, 5], [2, 9, 10, 12]]

        result = p_layer(state)

        self.assertEqual(matrix_to_hex(result), "5B17288A")

    def test_p_layer_zero(self):
        state = [[0, 0, 0, 0], [0, 0, 0, 0]]

        result = p_layer(state)

        self.assertEqual(result, state)

    def test_p_layer_ones(self):
        state = [[15, 15, 15, 15], [15, 15, 15, 15]]

        result = p_layer(state)

        self.assertEqual(result, state)

    def test_p_layer_first_bit(self):
        state = [[8, 0, 0, 0], [0, 0, 0, 0]]

        result = p_layer(state)

        self.assertEqual(matrix_to_hex(result), "00800000")

    def test_p_layer_last_bit(self):
        state = [[0, 0, 0, 0], [0, 0, 0, 1]]

        result = p_layer(state)

        self.assertEqual(matrix_to_hex(result), "00008000")

    def test_p_layer_invalid_dimensions(self):
        state = hex_to_matrix("123456789ABCDEF0")

        with self.assertRaises(ValueError):
            p_layer(state)

    def test_mix_xors(self):
        state = [[1, 6, 9, 5], [2, 9, 10, 12]]

        result = mix_xors(state)

        self.assertEqual(matrix_to_hex(result), "3608269B")

    def test_mix_xors_zero(self):
        state = [[0, 0, 0, 0], [0, 0, 0, 0]]

        result = mix_xors(state)

        self.assertEqual(result, state)

    def test_mix_xors_invalid_dimensions(self):
        state = hex_to_matrix("123456789ABCDEF0")

        with self.assertRaises(ValueError):
            mix_xors(state)

    def test_permutation_and_mix_xors(self):
        state = [[1, 6, 9, 5], [2, 9, 10, 12]]

        result = mix_xors(p_layer(state))

        self.assertEqual(matrix_to_hex(result), "2C0699FF")

class TestKeyExpansion(unittest.TestCase):

    def test_number_of_keys(self):
        keys, _ = key_expansion("169529ACFD59B08BF85A2130")

        self.assertEqual(len(keys), 33)

    def test_number_of_rounds(self):
        _, trace = key_expansion("169529ACFD59B08BF85A2130")

        self.assertEqual(len(trace), 32)

    def test_initial_key(self):
        keys, _ = key_expansion("169529ACFD59B08BF85A2130")

        self.assertEqual(
            matrix_to_hex(keys[0]),
            "169529ACFD59B08B"
        )

    def test_all_feistel(self):
        _, trace = key_expansion("000000000000000000000000")

        for _, bit, structure, _, _ in trace:
            self.assertEqual(bit, 0)
            self.assertEqual(structure, "Feistel")

    def test_all_sp(self):
        _, trace = key_expansion("0000000000000000FFFFFFFF")

        for _, bit, structure, _, _ in trace:
            self.assertEqual(bit, 1)
            self.assertEqual(structure, "SP")

    def test_key_dimensions(self):
        keys, _ = key_expansion("169529ACFD59B08BF85A2130")

        for key in keys:
            self.assertEqual(len(key), 4)

            for row in key:
                self.assertEqual(len(row), 4)

                for value in row:
                    self.assertTrue(0 <= value <= 15)

    def test_deterministic_expansion(self):
        key = "169529ACFD59B08BF85A2130"

        keys1, _ = key_expansion(key)
        keys2, _ = key_expansion(key)

        self.assertEqual(keys1, keys2)

    def test_expansion_continuity(self):
        keys, trace = key_expansion("169529ACFD59B08BF85A2130")

        for i, _, _, current, following in trace:
            self.assertEqual(current, matrix_to_hex(keys[i]))
            self.assertEqual(following, matrix_to_hex(keys[i + 1]))

    def test_feistel_preserves_left_half(self):
        rk = hex_to_matrix("169529ACFD59B08B")

        result = expand_feistel(rk, 0)

        self.assertEqual(result[2:], rk[:2])

    def test_expansion_does_not_modify_original(self):
        rk = hex_to_matrix("169529ACFD59B08B")

        expand_feistel(rk, 5)
        expand_sp(rk, 5)

        self.assertEqual(
            matrix_to_hex(rk),
            "169529ACFD59B08B"
        )

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            key_expansion("1234")

class TestSFN(unittest.TestCase):

    def test_encrypt_sp_decrypt_sp(self):
        state = hex_to_matrix("123456789ABCDEF0")
        rk = hex_to_matrix("169529ACFD59B08B")

        encrypted = encrypt_sp(state, rk)
        recovered = decrypt_sp(encrypted, rk)

        self.assertEqual(recovered, state)

    def test_encrypt_feistel_decrypt_feistel(self):
        state = hex_to_matrix("123456789ABCDEF0")
        rk = hex_to_matrix("169529ACFD59B08B")

        encrypted = encrypt_feistel(state, rk)
        recovered = decrypt_feistel(encrypted, rk)

        self.assertEqual(recovered, state)

    def test_official_encryption_vectors(self):
        for plaintext, key, expected in TEST_VECTORS:
            with self.subTest(key=key, plaintext=plaintext):
                result, _ = encrypt(plaintext, key)
                self.assertEqual(result, expected)

    def test_official_decryption_vectors(self):
        for plaintext, key, ciphertext in TEST_VECTORS:
            with self.subTest(key=key, ciphertext=ciphertext):
                result, _ = decrypt(ciphertext, key)
                self.assertEqual(result, plaintext)

    def test_encryption_decryption(self):
        plaintext = "123456789ABCDEF0"
        key = "ABCDEF1234567890ABCDEF12"

        ciphertext, _ = encrypt(plaintext, key)
        recovered, _ = decrypt(ciphertext, key)

        self.assertEqual(recovered, plaintext)

    def test_encryption_rounds(self):
        _, trace = encrypt(
            "0000000000000000",
            "000000000000000000000000"
        )

        self.assertEqual(len(trace), 32)
        self.assertEqual(trace[0][0], 0)
        self.assertEqual(trace[-1][0], 31)

    def test_decryption_rounds(self):
        _, trace = decrypt(
            "308D4520E35AE7B2",
            "000000000000000000000000"
        )

        self.assertEqual(len(trace), 32)
        self.assertEqual(trace[0][0], 31)
        self.assertEqual(trace[-1][0], 0)

    def test_reverse_round_states(self):
        plaintext = "673605E0856A91FB"
        key = "169529ACFD59B08BF85A2130"

        ciphertext, enc_trace = encrypt(plaintext, key)
        _, dec_trace = decrypt(ciphertext, key)

        for enc, dec in zip(enc_trace, reversed(dec_trace)):
            self.assertEqual(enc[0], dec[0])
            self.assertEqual(enc[3], dec[4])
            self.assertEqual(enc[4], dec[3])

    def test_invalid_plaintext(self):
        with self.assertRaises(ValueError):
            encrypt("1234", "000000000000000000000000")

    def test_invalid_ciphertext(self):
        with self.assertRaises(ValueError):
            decrypt("1234", "000000000000000000000000")

class TestAvalanche(unittest.TestCase):

    def test_flip_first_bit(self):
        result = flip_bit("0000000000000000", 0)

        self.assertEqual(result, "8000000000000000")

    def test_flip_last_bit(self):
        result = flip_bit("0000000000000000", 63)

        self.assertEqual(result, "0000000000000001")

    def test_flip_bit_twice(self):
        plaintext = "123456789ABCDEF0"

        modified = flip_bit(plaintext, 15)
        recovered = flip_bit(modified, 15)

        self.assertEqual(recovered, plaintext)

    def test_invalid_bit_position(self):
        with self.assertRaises(ValueError):
            flip_bit("0000000000000000", 64)

    def test_hamming_distance_zero(self):
        result = hamming_distance(
            "0000000000000000",
            "0000000000000000"
        )

        self.assertEqual(result, 0)

    def test_hamming_distance_maximum(self):
        result = hamming_distance(
            "0000000000000000",
            "FFFFFFFFFFFFFFFF"
        )

        self.assertEqual(result, 64)

    def test_hamming_distance_one(self):
        result = hamming_distance(
            "0000000000000000",
            "0000000000000001"
        )

        self.assertEqual(result, 1)

    def test_individual_avalanche(self):
        result = avalanche_test(
            "0000000000000000",
            "000000000000000000000000",
            63
        )

        self.assertEqual(result["changed_bits"], 28)
        self.assertEqual(result["percentage"], 43.75)

    def test_avalanche_differences(self):
        result = avalanche_test(
            "0000000000000000",
            "000000000000000000000000",
            63
        )

        self.assertEqual(len(result["differences"]), 64)

        self.assertEqual(
            sum(result["differences"]),
            result["changed_bits"]
        )

    def test_full_avalanche(self):
        result = full_avalanche_test(
            "0000000000000000",
            "000000000000000000000000"
        )

        self.assertEqual(result["total_experiments"], 64)
        self.assertEqual(len(result["results"]), 64)
        self.assertEqual(result["minimum"], 21)
        self.assertEqual(result["maximum"], 40)

        self.assertAlmostEqual(
            result["average"],
            31.640625
        )

        self.assertAlmostEqual(
            result["average_percentage"],
            49.4384765625
        )


if __name__ == "__main__":
    unittest.main()