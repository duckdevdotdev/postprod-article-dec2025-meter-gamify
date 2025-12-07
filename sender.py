import requests
import sqlite3
from settings import EXOLVE_API_KEY, SENDER_NUMBER, logger, DB_NAME


def send_sms_via_exolve(phone, text):
    """Обертка для отправки SMS через API."""
    url = "https://api.exolve.ru/messaging/v1/SendSMS"
    headers = {"Authorization": f"Bearer {EXOLVE_API_KEY}"}
    payload = {
        "number": SENDER_NUMBER,
        "destination": phone,
        "text": text
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
        logger.info(f"SMS успешно отправлено на {phone}")
        return True
    except Exception as e:
        logger.error(f"Ошибка отправки SMS на {phone}: {e}")
        return False


def run_day_1_campaign():
    """Основная рассылка первого дня."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT phone, name, streak_count FROM residents WHERE current_status='pending'")
        rows = cursor.fetchall()

    count = 0
    for row in rows:
        phone, name, streak = row

        # Динамический контент (сжатый для экономии символов)
        if streak >= 3:
            msg = f"{name}, стрик {streak} мес! Сдайте Свет+Воду сегодня - скидка 2% ваша!"
        elif streak > 0:
            msg = f"{name}, не сбавляйте темп! Стрик {streak} мес. Ждем Свет+Воду."
        else:
            msg = f"{name}, прием показаний. Начните серию побед! Ответ: Свет+Вода"

        if send_sms_via_exolve(phone, msg):
            with sqlite3.connect(DB_NAME) as conn:
                conn.cursor().execute("UPDATE residents SET current_status='waiting' WHERE phone=?", (phone,))
                conn.commit()
            count += 1

    logger.info(f"Кампания День 1 завершена. Отправлено сообщений: {count}.")