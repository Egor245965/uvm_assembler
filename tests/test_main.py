import os
import tempfile
import unittest

from src.main import (
    ADDRESS_BITS,
    CONST_BITS,
    INSTRUCTION_SIZE,
    MAX_ADDRESS,
    MAX_CONST,
    assemble_program,
    bit_mask,
    encode_command,
    format_bytes,
    load_yaml_program,
    max_value_for_bits,
    translate_command,
    translate_program,
    validate_operand,
    write_binary,
)


class TestAssemblerStage2(unittest.TestCase):
    def test_load_const(self):
        command = {
            "command": "load_const",
            "value": 548,
        }

        result = translate_command(command)

        self.assertEqual(
            result,
            {
                "command": "load_const",
                "A": 10,
                "B": 548,
            },
        )

    def test_read_mem(self):
        command = {
            "command": "read_mem",
            "address": 742,
        }

        result = translate_command(command)

        self.assertEqual(result["A"], 7)
        self.assertEqual(result["B"], 742)

    def test_write_mem(self):
        command = {
            "command": "write_mem",
            "address": 39,
        }

        result = translate_command(command)

        self.assertEqual(result["A"], 16)
        self.assertEqual(result["B"], 39)

    def test_ge(self):
        command = {
            "command": "ge",
            "address": 989,
        }

        result = translate_command(command)

        self.assertEqual(result["A"], 1)
        self.assertEqual(result["B"], 989)

    def test_translate_program(self):
        commands = [
            {
                "command": "load_const",
                "value": 548,
            },
            {
                "command": "read_mem",
                "address": 742,
            },
        ]

        result = translate_program(commands)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["A"], 10)
        self.assertEqual(result[1]["A"], 7)

    def test_unknown_command(self):
        command = {
            "command": "unknown",
            "address": 1,
        }

        with self.assertRaises(ValueError):
            translate_command(command)

    def test_maximum_constant(self):
        validate_operand(
            MAX_CONST,
            MAX_CONST,
        )

    def test_constant_overflow(self):
        with self.assertRaises(ValueError):
            validate_operand(
                MAX_CONST + 1,
                MAX_CONST,
            )

    def test_maximum_address(self):
        validate_operand(
            MAX_ADDRESS,
            MAX_ADDRESS,
        )

    def test_address_overflow(self):
        with self.assertRaises(ValueError):
            validate_operand(
                MAX_ADDRESS + 1,
                MAX_ADDRESS,
            )

    def test_negative_operand(self):
        with self.assertRaises(ValueError):
            validate_operand(
                -1,
                MAX_ADDRESS,
            )

    def test_non_integer_operand(self):
        with self.assertRaises(ValueError):
            validate_operand(
                "742",
                MAX_ADDRESS,
            )

    def test_load_yaml_program(self):
        content = (
            "commands:\n"
            "  - command: load_const\n"
            "    value: 548\n"
        )

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False,
            suffix=".yaml",
        ) as file:
            file.write(content)
            path = file.name

        try:
            commands = load_yaml_program(path)

            self.assertEqual(
                commands,
                [
                    {
                        "command": "load_const",
                        "value": 548,
                    }
                ],
            )
        finally:
            os.remove(path)

    def test_max_value_for_const_bits(self):
        result = max_value_for_bits(
            CONST_BITS
        )

        self.assertEqual(result, MAX_CONST)

    def test_max_value_for_address_bits(self):
        result = max_value_for_bits(
            ADDRESS_BITS
        )

        self.assertEqual(result, MAX_ADDRESS)

    def test_opcode_bit_mask(self):
        self.assertEqual(
            bit_mask(5),
            31,
        )

    def test_load_const_machine_code(self):
        command = {
            "command": "load_const",
            "A": 10,
            "B": 548,
        }

        result = encode_command(command)

        self.assertEqual(
            result,
            bytes(
                [
                    0x8A,
                    0x44,
                    0x00,
                    0x00,
                    0x00,
                ]
            ),
        )

    def test_read_mem_machine_code(self):
        command = {
            "command": "read_mem",
            "A": 7,
            "B": 742,
        }

        result = encode_command(command)

        self.assertEqual(
            result,
            bytes(
                [
                    0xC7,
                    0x5C,
                    0x00,
                    0x00,
                    0x00,
                ]
            ),
        )

    def test_write_mem_machine_code(self):
        command = {
            "command": "write_mem",
            "A": 16,
            "B": 39,
        }

        result = encode_command(command)

        self.assertEqual(
            result,
            bytes(
                [
                    0xF0,
                    0x04,
                    0x00,
                    0x00,
                    0x00,
                ]
            ),
        )

    def test_ge_machine_code(self):
        command = {
            "command": "ge",
            "A": 1,
            "B": 989,
        }

        result = encode_command(command)

        self.assertEqual(
            result,
            bytes(
                [
                    0xA1,
                    0x7B,
                    0x00,
                    0x00,
                    0x00,
                ]
            ),
        )

    def test_instruction_size(self):
        command = {
            "command": "load_const",
            "A": 10,
            "B": 548,
        }

        result = encode_command(command)

        self.assertEqual(
            len(result),
            INSTRUCTION_SIZE,
        )

    def test_little_endian_order(self):
        command = {
            "command": "load_const",
            "A": 10,
            "B": 548,
        }

        result = encode_command(command)

        self.assertEqual(result[0], 0x8A)
        self.assertEqual(result[1], 0x44)

    def test_assemble_program_size(self):
        program = [
            {
                "command": "load_const",
                "A": 10,
                "B": 548,
            },
            {
                "command": "read_mem",
                "A": 7,
                "B": 742,
            },
            {
                "command": "write_mem",
                "A": 16,
                "B": 39,
            },
            {
                "command": "ge",
                "A": 1,
                "B": 989,
            },
        ]

        result = assemble_program(program)

        self.assertEqual(
            len(result),
            20,
        )

    def test_assemble_program_bytes(self):
        program = [
            {
                "command": "load_const",
                "A": 10,
                "B": 548,
            },
            {
                "command": "read_mem",
                "A": 7,
                "B": 742,
            },
        ]

        result = assemble_program(program)

        expected = bytes(
            [
                0x8A,
                0x44,
                0x00,
                0x00,
                0x00,
                0xC7,
                0x5C,
                0x00,
                0x00,
                0x00,
            ]
        )

        self.assertEqual(
            result,
            expected,
        )

    def test_format_bytes(self):
        machine_code = bytes(
            [
                0x8A,
                0x44,
                0x00,
            ]
        )

        result = format_bytes(
            machine_code
        )

        self.assertEqual(
            result,
            "0x8A, 0x44, 0x00",
        )

    def test_write_binary(self):
        machine_code = bytes(
            [
                0x8A,
                0x44,
                0x00,
                0x00,
                0x00,
            ]
        )

        with tempfile.NamedTemporaryFile(
            delete=False,
        ) as file:
            path = file.name

        try:
            write_binary(
                path,
                machine_code,
            )

            with open(
                path,
                "rb",
            ) as file:
                result = file.read()

            self.assertEqual(
                result,
                machine_code,
            )
        finally:
            os.remove(path)

    def test_boolean_operand(self):
        with self.assertRaises(ValueError):
            validate_operand(
                True,
                MAX_CONST,
            )

    def test_non_string_command_name(self):
        command = {
            "command": [],
            "address": 1,
        }

        with self.assertRaises(ValueError):
            translate_command(command)


if __name__ == "__main__":
    unittest.main()
