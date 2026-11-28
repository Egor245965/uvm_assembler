import argparse
import os

import yaml


LOAD_CONST_OPCODE = 10
READ_MEM_OPCODE = 7
WRITE_MEM_OPCODE = 16
GE_OPCODE = 1

OPCODE_BITS = 5
CONST_BITS = 30
ADDRESS_BITS = 20
INSTRUCTION_SIZE = 5
MIN_OPERAND = 0

MAX_CONST = (1 << CONST_BITS) - 1
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1

COMMAND_SPECS = {
    "load_const": {
        "opcode": LOAD_CONST_OPCODE,
        "operand": "value",
        "bits": CONST_BITS,
    },
    "read_mem": {
        "opcode": READ_MEM_OPCODE,
        "operand": "address",
        "bits": ADDRESS_BITS,
    },
    "write_mem": {
        "opcode": WRITE_MEM_OPCODE,
        "operand": "address",
        "bits": ADDRESS_BITS,
    },
    "ge": {
        "opcode": GE_OPCODE,
        "operand": "address",
        "bits": ADDRESS_BITS,
    },
}


def create_parser():
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины"
    )
    parser.add_argument(
        "--source",
        required=True,
        help="Путь к YAML-файлу программы",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "--test-mode",
        action="store_true",
        help="Вывести машинный код в байтовом формате",
    )
    return parser


def validate_args(args):
    if not os.path.isfile(args.source):
        raise ValueError(
            "Исходный файл программы не найден"
        )

    if not args.output.strip():
        raise ValueError(
            "Путь к выходному файлу не может быть пустым"
        )


def load_yaml_program(path):
    try:
        with open(
            path,
            "r",
            encoding="utf-8",
        ) as file:
            data = yaml.safe_load(file)

    except yaml.YAMLError as error:
        raise ValueError(
            "Некорректный YAML-файл"
        ) from error

    if not isinstance(data, dict):
        raise ValueError(
            "Корневой элемент YAML должен быть объектом"
        )

    commands = data.get("commands")

    if not isinstance(commands, list):
        raise ValueError(
            "Поле commands должно содержать список"
        )

    return commands


def max_value_for_bits(bits):
    return (1 << bits) - 1


def validate_operand(value, max_value):
    if type(value) is not int:
        raise ValueError(
            "Операнд команды должен быть целым числом"
        )

    if value < MIN_OPERAND or value > max_value:
        raise ValueError(
            "Операнд команды выходит за допустимый диапазон"
        )


def translate_command(command_data):
    if not isinstance(command_data, dict):
        raise ValueError(
            "Описание команды должно быть объектом"
        )

    command_name = command_data.get("command")

    if not isinstance(command_name, str):
        raise ValueError(
            "Имя команды должно быть строкой"
        )

    spec = COMMAND_SPECS.get(command_name)

    if spec is None:
        raise ValueError(
            f"Неизвестная команда: {command_name}"
        )

    operand_name = spec["operand"]

    if operand_name not in command_data:
        raise ValueError(
            f"Отсутствует операнд: {operand_name}"
        )

    operand = command_data[operand_name]
    max_value = max_value_for_bits(spec["bits"])
    validate_operand(operand, max_value)

    return {
        "command": command_name,
        "A": spec["opcode"],
        "B": operand,
    }


def translate_program(commands):
    return [
        translate_command(command)
        for command in commands
    ]


def bit_mask(bits):
    return (1 << bits) - 1


def encode_command(command):
    spec = COMMAND_SPECS[command["command"]]
    opcode_mask = bit_mask(OPCODE_BITS)
    operand_mask = bit_mask(spec["bits"])

    opcode = command["A"] & opcode_mask
    operand = command["B"] & operand_mask

    machine_value = (
        opcode
        | (operand << OPCODE_BITS)
    )

    return machine_value.to_bytes(
        INSTRUCTION_SIZE,
        byteorder="little",
    )


def assemble_program(program):
    return b"".join(
        encode_command(command)
        for command in program
    )


def write_binary(path, machine_code):
    with open(path, "wb") as file:
        file.write(machine_code)


def format_bytes(machine_code):
    return ", ".join(
        f"0x{byte:02X}"
        for byte in machine_code
    )


def print_test_bytes(program):
    print("Машинный код:")

    for command in program:
        encoded = encode_command(command)
        print(format_bytes(encoded))


def main():
    parser = create_parser()
    args = parser.parse_args()

    try:
        validate_args(args)
        commands = load_yaml_program(args.source)
        program = translate_program(commands)
        machine_code = assemble_program(program)

        write_binary(
            args.output,
            machine_code,
        )

        print(
            f"Размер двоичного файла: "
            f"{len(machine_code)} байт"
        )

        if args.test_mode:
            print_test_bytes(program)

    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
