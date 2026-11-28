import argparse
import os

import yaml


LOAD_CONST_OPCODE = 10
READ_MEM_OPCODE = 7
WRITE_MEM_OPCODE = 16
GE_OPCODE = 1

CONST_BITS = 30
ADDRESS_BITS = 20

MAX_CONST = (1 << CONST_BITS) - 1
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1

COMMAND_SPECS = {
    "load_const": {
        "opcode": LOAD_CONST_OPCODE,
        "operand": "value",
        "max_value": MAX_CONST,
    },
    "read_mem": {
        "opcode": READ_MEM_OPCODE,
        "operand": "address",
        "max_value": MAX_ADDRESS,
    },
    "write_mem": {
        "opcode": WRITE_MEM_OPCODE,
        "operand": "address",
        "max_value": MAX_ADDRESS,
    },
    "ge": {
        "opcode": GE_OPCODE,
        "operand": "address",
        "max_value": MAX_ADDRESS,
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
        help="Вывести внутреннее представление",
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


def validate_operand(value, max_value):
    if not isinstance(value, int):
        raise ValueError(
            "Операнд команды должен быть целым числом"
        )

    if value < 0 or value > max_value:
        raise ValueError(
            "Операнд команды выходит за допустимый диапазон"
        )


def translate_command(command_data):
    if not isinstance(command_data, dict):
        raise ValueError(
            "Описание команды должно быть объектом"
        )

    command_name = command_data.get("command")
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

    validate_operand(
        operand,
        spec["max_value"],
    )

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


def print_internal(program):
    print("Внутреннее представление:")

    for command in program:
        print(
            f"A={command['A']}, "
            f"B={command['B']}"
        )


def main():
    parser = create_parser()
    args = parser.parse_args()

    try:
        validate_args(args)

        commands = load_yaml_program(
            args.source
        )

        program = translate_program(commands)

        if args.test_mode:
            print_internal(program)

    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()