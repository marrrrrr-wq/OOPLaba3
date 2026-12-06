import csv
import os
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from typing import Iterator
from models import AddressRecord


class FileParser(ABC):
    """Абстрактный базовый класс (контракт) для парсеров справочников."""

    @abstractmethod
    def parse(self, file_path: str) -> Iterator[AddressRecord]:
        """Потоково считывает файл и возвращает итератор записей AddressRecord."""
        pass


class CsvFileParser(FileParser):
    """Парсер справочника в формате CSV (разделитель ';')."""

    def parse(self, file_path: str) -> Iterator[AddressRecord]:
        try:
            with open(file_path, mode="r", encoding="utf-8") as file:
                reader = csv.DictReader(file, delimiter=";")
                for row in reader:
                    try:
                        yield AddressRecord(
                            city=row["city"].strip(),
                            street=row["street"].strip(),
                            house=row["house"].strip(),
                            floor=int(row["floor"].strip()),
                        )
                    except (KeyError, ValueError, TypeError):
                        # Пропускаем поврежденные строки, не роняя программу
                        continue
        except UnicodeDecodeError:
            raise ValueError("Ошибка кодировки файла CSV. Ожидается UTF-8.")
        except csv.Error as e:
            raise ValueError(f"Ошибка структуры CSV-файла: {e}")


class XmlFileParser(FileParser):
    """Потоковый парсер справочника в формате XML (оптимизирован для больших файлов)."""

    def parse(self, file_path: str) -> Iterator[AddressRecord]:
        try:
            context = ET.iterparse(file_path, events=("end",))
            for _, elem in context:
                if elem.tag == "item":
                    attrib = elem.attrib
                    try:
                        yield AddressRecord(
                            city=attrib["city"].strip(),
                            street=attrib["street"].strip(),
                            house=attrib["house"].strip(),
                            floor=int(attrib["floor"].strip()),
                        )
                    except (KeyError, ValueError, TypeError):
                        pass
                    finally:
                        # Очищаем элемент из оперативной памяти сразу после обработки
                        elem.clear()
        except ET.ParseError as e:
            raise ValueError(f"Ошибка синтаксиса XML-файла: {e}")


class ParserFactory:
    """Фабрика для выбора подходящего парсера по расширению файла."""

    _PARSERS = {
        ".csv": CsvFileParser,
        ".xml": XmlFileParser,
    }

    @classmethod
    def get_parser(cls, file_path: str) -> FileParser:
        _, ext = os.path.splitext(file_path.lower())
        parser_class = cls._PARSERS.get(ext)
        if not parser_class:
            raise ValueError(f"Неподдерживаемый формат файла: '{ext}'. Ожидается .csv или .xml.")
        return parser_class()

