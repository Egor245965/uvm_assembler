import os
import tempfile
import unittest

from src.main import (
    MAX_ADDRESS,
    MAX_CONST,
    load_yaml_program,
    translate_command,
    translate_program,
    validate_operand,
)


class TestAssemblerStage1(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()