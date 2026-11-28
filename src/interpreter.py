import argparse
import os
import xml.etree.ElementTree

from src.main import (
    ADDRESS_BITS,
    CONST_BITS,
    GE_OPCODE,
    INSTRUCTION_SIZE,
    LOAD_CONST_OPCODE,
    MAX_ADDRESS,
    OPCODE_BITS,
    READ_MEM_OPCODE,
    WRITE_MEM_OPCODE,
    bit_mask,
)


MIN_ADDRESS = 0

OPCODE_NAMES = {
    LOAD_CONST_OPCODE: "load_const",
    READ_MEM_OPCODE: "read_mem",
    WRITE_MEM_OPCODE: "write_mem",
    GE_OPCODE: "ge",
}


def create_parser():
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины"
    )
    parser.add_argument(
        "--binary",
        required=True,
        help="Путь к бинарному файлу программы",
    )
    parser.add_argument(
        "--dump",
        required=True,
        help="Путь к XML-файлу дампа памяти",
    )
    parser.add_argument(
        "--start-address",
        required=True,
        type=int,
        help="Начальный адрес дампа памяти",
    )
    parser.add_argument(
        "--end-address",
        required=True,
        type=int,
        help="Конечный адрес дампа памяти",
    )
    return parser


def validate_args(args):
    if not os.path.isfile(args.binary):
        raise ValueError(
            "Бинарный файл программы не найден"
        )

    if not args.dump.strip():
        raise ValueError(
            "Путь к файлу дампа не может быть пустым"
        )

    if args.start_address < MIN_ADDRESS:
        raise ValueError(
            "Начальный адрес не может быть отрицательным"
        )

    if args.end_address > MAX_ADDRESS:
        raise ValueError(
            "Конечный адрес превышает размер памяти"
        )

    if args.start_address > args.end_address:
        raise ValueError(
            "Начальный адрес больше конечного"
        )


def read_binary(path):
    with open(path, "rb") as file:
        command_memory = file.read()

    if len(command_memory) % INSTRUCTION_SIZE:
        raise ValueError(
            "Некорректный размер бинарного файла"
        )

    return command_memory


def decode_instruction(machine_code):
    if len(machine_code) != INSTRUCTION_SIZE:
        raise ValueError(
            "Некорректный размер команды"
        )

    machine_value = int.from_bytes(
        machine_code,
        byteorder="little",
    )
    opcode = machine_value & bit_mask(
        OPCODE_BITS
    )

    if opcode not in OPCODE_NAMES:
        raise ValueError(
            f"Неизвестный код операции: {opcode}"
        )

    operand_bits = ADDRESS_BITS
    if opcode == LOAD_CONST_OPCODE:
        operand_bits = CONST_BITS

    operand = (
        machine_value >> OPCODE_BITS
    ) & bit_mask(operand_bits)

    return {
        "command": OPCODE_NAMES[opcode],
        "A": opcode,
        "B": operand,
    }


def execute_instruction(
    instruction,
    accumulator,
    data_memory,
):
    command = instruction["command"]
    operand = instruction["B"]

    if command == "load_const":
        return operand

    if command == "read_mem":
        return data_memory.get(operand, 0)

    if command == "write_mem":
        data_memory[operand] = accumulator
        return accumulator

    if command == "ge":
        second_operand = data_memory.get(
            operand,
            0,
        )
        return int(
            accumulator >= second_operand
        )

    raise ValueError(
        f"Неизвестная команда: {command}"
    )


def run_program(command_memory):
    data_memory = {}
    accumulator = 0

    for offset in range(
        0,
        len(command_memory),
        INSTRUCTION_SIZE,
    ):
        machine_code = command_memory[
            offset:offset + INSTRUCTION_SIZE
        ]
        instruction = decode_instruction(
            machine_code
        )
        accumulator = execute_instruction(
            instruction,
            accumulator,
            data_memory,
        )

    return data_memory, accumulator


def create_memory_element(
    data_memory,
    start_address,
    end_address,
):
    root = xml.etree.ElementTree.Element(
        "memory",
        start=str(start_address),
        end=str(end_address),
    )

    for address in range(
        start_address,
        end_address + 1,
    ):
        cell = xml.etree.ElementTree.SubElement(
            root,
            "cell",
            address=str(address),
        )
        cell.text = str(
            data_memory.get(address, 0)
        )

    return root


def write_memory_dump(
    path,
    data_memory,
    start_address,
    end_address,
):
    root = create_memory_element(
        data_memory,
        start_address,
        end_address,
    )

    tree = xml.etree.ElementTree.ElementTree(root)
    xml.etree.ElementTree.indent(tree, space="  ")
    tree.write(
        path,
        encoding="utf-8",
        xml_declaration=True,
    )


def main():
    parser = create_parser()
    args = parser.parse_args()

    try:
        validate_args(args)
        command_memory = read_binary(
            args.binary
        )
        data_memory, accumulator = run_program(
            command_memory
        )
        write_memory_dump(
            args.dump,
            data_memory,
            args.start_address,
            args.end_address,
        )

        print("Выполнение программы завершено.")
        print(
            f"Значение аккумулятора: {accumulator}"
        )
        print(
            f"Дамп памяти сохранён: {args.dump}"
        )

    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
