
import os
import tempfile
import unittest
import xml.etree.ElementTree

from src.interpreter import (
    decode_instruction,
    execute_instruction,
    read_binary,
    run_program,
    write_memory_dump,
)
from src.main import encode_command


class TestInterpreterStage3(unittest.TestCase):
    def test_decode_load_const(self):
        machine_code = bytes(
            [
                0x8A,
                0x44,
                0x00,
                0x00,
                0x00,
            ]
        )

        result = decode_instruction(machine_code)

        self.assertEqual(result["command"], "load_const")
        self.assertEqual(result["A"], 10)
        self.assertEqual(result["B"], 548)

    def test_decode_read_mem(self):
        machine_code = bytes(
            [
                0xC7,
                0x5C,
                0x00,
                0x00,
                0x00,
            ]
        )

        result = decode_instruction(machine_code)

        self.assertEqual(result["command"], "read_mem")
        self.assertEqual(result["A"], 7)
        self.assertEqual(result["B"], 742)

    def test_decode_write_mem(self):
        machine_code = bytes(
            [
                0xF0,
                0x04,
                0x00,
                0x00,
                0x00,
            ]
        )

        result = decode_instruction(machine_code)

        self.assertEqual(result["command"], "write_mem")
        self.assertEqual(result["A"], 16)
        self.assertEqual(result["B"], 39)

    def test_decode_ge(self):
        machine_code = bytes(
            [
                0xA1,
                0x7B,
                0x00,
                0x00,
                0x00,
            ]
        )

        result = decode_instruction(machine_code)

        self.assertEqual(result["command"], "ge")
        self.assertEqual(result["A"], 1)
        self.assertEqual(result["B"], 989)

    def test_invalid_instruction_size(self):
        machine_code = bytes(
            [
                0x8A,
                0x44,
            ]
        )

        with self.assertRaises(ValueError):
            decode_instruction(machine_code)

    def test_unknown_opcode(self):
        machine_code = bytes(
            [
                0x1F,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )

        with self.assertRaises(ValueError):
            decode_instruction(machine_code)

    def test_execute_load_const(self):
        instruction = {
            "command": "load_const",
            "A": 10,
            "B": 25,
        }

        result = execute_instruction(
            instruction,
            0,
            {},
        )

        self.assertEqual(result, 25)

    def test_execute_read_mem(self):
        instruction = {
            "command": "read_mem",
            "A": 7,
            "B": 100,
        }

        data_memory = {
            100: 42,
        }

        result = execute_instruction(
            instruction,
            0,
            data_memory,
        )

        self.assertEqual(result, 42)

    def test_read_empty_memory(self):
        instruction = {
            "command": "read_mem",
            "A": 7,
            "B": 100,
        }

        result = execute_instruction(
            instruction,
            0,
            {},
        )

        self.assertEqual(result, 0)

    def test_execute_write_mem(self):
        instruction = {
            "command": "write_mem",
            "A": 16,
            "B": 100,
        }

        data_memory = {}

        accumulator = execute_instruction(
            instruction,
            55,
            data_memory,
        )

        self.assertEqual(
            data_memory[100],
            55,
        )
        self.assertEqual(
            accumulator,
            55,
        )

    def test_ge_not_implemented_stage3(self):
        instruction = {
            "command": "ge",
            "A": 1,
            "B": 100,
        }

        with self.assertRaises(ValueError):
            execute_instruction(
                instruction,
                10,
                {},
            )

    def test_copy_array_program(self):
        program = []

        values = [
            15,
            28,
            41,
            54,
        ]

        for index, value in enumerate(values):
            program.append(
                encode_command(
                    {
                        "command": "load_const",
                        "A": 10,
                        "B": value,
                    }
                )
            )
            program.append(
                encode_command(
                    {
                        "command": "write_mem",
                        "A": 16,
                        "B": 100 + index,
                    }
                )
            )

        for index in range(len(values)):
            program.append(
                encode_command(
                    {
                        "command": "read_mem",
                        "A": 7,
                        "B": 100 + index,
                    }
                )
            )
            program.append(
                encode_command(
                    {
                        "command": "write_mem",
                        "A": 16,
                        "B": 200 + index,
                    }
                )
            )

        command_memory = b"".join(program)

        data_memory, accumulator = run_program(
            command_memory
        )

        self.assertEqual(
            [
                data_memory[100],
                data_memory[101],
                data_memory[102],
                data_memory[103],
            ],
            values,
        )

        self.assertEqual(
            [
                data_memory[200],
                data_memory[201],
                data_memory[202],
                data_memory[203],
            ],
            values,
        )

        self.assertEqual(accumulator, 54)

    def test_write_memory_dump(self):
        data_memory = {
            100: 15,
            101: 28,
        }

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".xml",
        ) as file:
            path = file.name

        try:
            write_memory_dump(
                path,
                data_memory,
                100,
                102,
            )

            tree = xml.etree.ElementTree.parse(path)
            root = tree.getroot()
            cells = root.findall("cell")

            self.assertEqual(
                root.get("start"),
                "100",
            )
            self.assertEqual(
                root.get("end"),
                "102",
            )
            self.assertEqual(
                cells[0].text,
                "15",
            )
            self.assertEqual(
                cells[1].text,
                "28",
            )
            self.assertEqual(
                cells[2].text,
                "0",
            )
        finally:
            os.remove(path)

    def test_read_binary(self):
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
            file.write(machine_code)
            path = file.name

        try:
            result = read_binary(path)

            self.assertEqual(
                result,
                machine_code,
            )
        finally:
            os.remove(path)

    def test_invalid_binary_size(self):
        machine_code = bytes(
            [
                0x8A,
                0x44,
            ]
        )

        with tempfile.NamedTemporaryFile(
            delete=False,
        ) as file:
            file.write(machine_code)
            path = file.name

        try:
            with self.assertRaises(ValueError):
                read_binary(path)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
