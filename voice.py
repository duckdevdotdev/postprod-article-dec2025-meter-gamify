import requests
import sqlite3
from settings import EXOLVE_API_KEY, SENDER_NUMBER, logger, DB_NAME


def make_robot_call(phone, name, flat):
    url = "https://api.exolve.ru/call/v1/MakeVoiceMessage"
    headers = {"Authorization": f"Bearer {EXOLVE_API_KEY}"}

    # Динамическая персонализация
    tts_text = (
        f"Здравствуйте, {name}. Управляющая компания беспокоит. "
        f"По квартире номер {flat} не сданы показания счетчиков. "
        f"Прием закрывается сегодня. Пожалуйста, отправьте данные в СМС. Спасибо."
    )

    payload = {
        "source": SENDER_NUMBER,
        "destination": phone,
        "tts": {
            "text": tts_text,
            "voice": "alena",
            "emotion": "strict"
        }
    }

    try:
        requests.post(url, headers=headers, json=payload, timeout=10)
        logger.info(f"Звонок заказан для {phone} (кв. {flat})")
    except Exception as e:
        logger.error(f"Ошибка звонка на {phone}: {e}")


def run_day_3_campaign():
    """Финальный обзвон должников."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT phone, name, flat_number FROM residents WHERE current_status != 'submitted'")
        debtors = cursor.fetchall()

    logger.info(f"Запуск обзвона. Должников в списке: {len(debtors)}")

    for row in debtors:
        phone, name, flat = row
        make_robot_call(phone, name, flat)
        # Штрафная санкция: сбрасываем стрик в ноль
        with sqlite3.connect(DB_NAME) as conn:
            conn.cursor().execute("UPDATE residents SET streak_count = 0 WHERE phone=?", (phone,))
            conn.commit()