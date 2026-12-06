import os
import time
from analyzer import AnalysisResult, StatisticsCalculator
from parsers import ParserFactory


class ConsoleUI:
    """Отвечает за ввод команд от пользователя и форматированный вывод статистики."""

    @staticmethod
    def prompt_file_path() -> str:
        """Запрашивает путь к файлу или команду выхода."""
        return input(
            "\nВведите путь до файла-справочника (.csv или .xml) "
            "или 'exit' для завершения: "
        ).strip()

    @staticmethod
    def print_statistics(result: AnalysisResult, elapsed_seconds: float) -> None:
        """Выводит дубликаты, статистику по городам и время обработки."""
        print("\n" + "=" * 70)
        print(f"Всего обработано записей: {result.total_records}")

        # 1. Вывод дублирующихся записей
        print("\n--- 1. Дублирующиеся записи ---")
        if not result.duplicates:
            print("Дубликатов не найдено.")
        else:
            print(f"Найдено уникальных дублирующихся адресов: {len(result.duplicates)}")
            for record, count in result.duplicates:
                print(f"  • {record} — повторений: {count}")

        # 2. Вывод этажности по городам
        print("\n--- 2. Количество зданий по этажности в каждом городе ---")
        if not result.city_floor_stats:
            print("Нет данных о зданиях от 1 до 5 этажей.")
        else:
            header = (
                f"{'Город':<25} | {'1 эт.':>7} | {'2 эт.':>7} | "
                f"{'3 эт.':>7} | {'4 эт.':>7} | {'5 эт.':>7}"
            )
            print(header)
            print("-" * len(header))
            for city, floors in result.city_floor_stats.items():
                print(
                    f"{city:<25} | {floors[1]:>7} | {floors[2]:>7} | "
                    f"{floors[3]:>7} | {floors[4]:>7} | {floors[5]:>7}"
                )

        # 3. Время обработки файла
        print("\n--- 3. Время обработки файла ---")
        print(f"Затрачено времени: {elapsed_seconds:.3f} сек.")
        print("=" * 70)


class CityStatsApp:
    """Главный класс приложения, координирующий обработку файлов."""

    def __init__(self) -> None:
        self.ui = ConsoleUI()
        self.calculator = StatisticsCalculator()

    def run(self) -> None:
        """Запускает главный цикл приложения до команды выхода."""
        print("=== Анализатор справочников городов (CSV / XML) ===")
        print("Для выхода введите 'exit' или нажмите Ctrl+C.")

        while True:
            try:
                user_input = self.ui.prompt_file_path()
            except (KeyboardInterrupt, EOFError):
                print("\nПолучена команда завершения. Выход из программы.")
                break

            if not user_input:
                print("[Ошибка]: Путь к файлу не может быть пустым.")
                continue

            if user_input.lower() == "exit":
                print("Завершение работы программы.")
                break

            # Убираем лишние кавычки, если путь перетащили в консоль мышкой
            file_path = user_input.strip("\"'")

            if not os.path.exists(file_path):
                print(f"[Ошибка]: Файл не найден по пути '{file_path}'.")
                continue

            if not os.path.isfile(file_path):
                print(f"[Ошибка]: Указанный путь '{file_path}' является папкой, а не файлом.")
                continue

            try:
                print("Обработка файла, пожалуйста, подождите...")
                start_time = time.perf_counter()

                parser = ParserFactory.get_parser(file_path)
                records = parser.parse(file_path)
                result = self.calculator.analyze(records)

                elapsed_time = time.perf_counter() - start_time
                self.ui.print_statistics(result, elapsed_time)

            except ValueError as e:
                print(f"[Ошибка формата данных]: {e}")
            except OSError as e:
                print(f"[Ошибка чтения файла]: {e}")
            except Exception as e:
                print(f"[Непредвиденная ошибка]: {e}")


if __name__ == "__main__":
    app = CityStatsApp()
    app.run()
