from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterator, List, Tuple
from models import AddressRecord


@dataclass
class AnalysisResult:
    """Контейнер с результатами подсчёта статистики по файлу."""

    total_records: int
    duplicates: List[Tuple[AddressRecord, int]]
    city_floor_stats: Dict[str, Dict[int, int]]


class StatisticsCalculator:
    """Вычисляет статистику дубликатов и этажности зданий за один проход."""

    def analyze(self, records: Iterator[AddressRecord]) -> AnalysisResult:
        record_counts: Dict[AddressRecord, int] = defaultdict(int)
        city_floors: Dict[str, Dict[int, int]] = defaultdict(
            lambda: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        )
        total_records = 0

        for record in records:
            total_records += 1
            record_counts[record] += 1

            if 1 <= record.floor <= 5:
                city_floors[record.city][record.floor] += 1

        # Оставляем только те записи, которые встретились больше 1 раза
        duplicates = [
            (record, count)
            for record, count in record_counts.items()
            if count > 1
        ]
        # Сортируем дубликаты по убыванию количества повторений
        duplicates.sort(key=lambda item: item[1], reverse=True)

        # Сортируем города по алфавиту
        sorted_city_floors = dict(sorted(city_floors.items()))

        return AnalysisResult(
            total_records=total_records,
            duplicates=duplicates,
            city_floor_stats=sorted_city_floors,
        )
