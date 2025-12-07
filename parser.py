import re


def parse_readings(text):
    """
    Извлекает два целых числа из произвольного текста.
    Поддерживает форматы с пробелами, запятыми, плюсами и словами.
    """
    if not text: return None

    # 1. Оставляем только цифры и возможные разделители
    clean_text = re.sub(r'[^\d\s\+\.,]', ' ', text)

    # 2. Разбиваем строку по любым разделителям
    tokens = re.split(r'[\s\+\.,]+', clean_text)

    # 3. Оставляем только те токены, которые являются числами
    numbers = [int(t) for t in tokens if t.isdigit()]

    # Мы ожидаем ровно два показания (свет и вода)
    if len(numbers) == 2:
        return numbers[0], numbers[1]

    return None