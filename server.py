from flask import Flask, request, jsonify
from parser import parse_readings
from sender import send_sms_via_exolve
from settings import logger, DB_NAME
import sqlite3

app = Flask(__name__)


@app.route('/sms-webhook', methods=['POST'])
def incoming_sms():
    data = request.json
    sender = data.get('sender')
    text = data.get('text', '')

    if not sender:
        return jsonify({"status": "ignored"}), 400

    logger.info(f"Входящее SMS от {sender}: {text}")

    # 1. Ищем жильца в базе
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM residents WHERE phone=?", (sender,))
        resident = cursor.fetchone()  # возвращает кортеж

    if not resident:
        logger.warning(f"Неизвестный номер: {sender}")
        return jsonify({"status": "unknown_user"}), 200

    # resident индексы: 0-phone, 1-name, 2-flat, 3-status, 4-streak, 5-discount, 6-last_el, 7-last_wat

    # 2. Парсим данные
    readings = parse_readings(text)

    if not readings:
        send_sms_via_exolve(sender, "Ошибка. Пришлите только 2 числа: Свет+Вода (пр: 520+15)")
        return jsonify({"status": "parse_error"}), 200

    el_new, wat_new = readings
    el_old, wat_old = resident[6], resident[7]

    # 3. Валидация
    if el_new < el_old or wat_new < wat_old:
        send_sms_via_exolve(sender, f"Ошибка! Показания меньше старых ({el_old} и {wat_old}).")
    else:
        # 4. Успех
        new_streak = resident[4] + 1
        with sqlite3.connect(DB_NAME) as conn:
            conn.cursor().execute("""
                UPDATE residents 
                SET streak_count = ?, current_status = 'submitted', has_discount = 1,
                    last_electricity = ?, last_water = ?
                WHERE phone = ?
            """, (new_streak, el_new, wat_new, sender))
            conn.commit()

        send_sms_via_exolve(sender, f"Принято! Свет:{el_new}, Вода:{wat_new}. Стрик:{new_streak}. Скидка есть!")
        logger.info(f"Жилец {sender} успешно сдал показания.")

    return jsonify({"status": "ok"}), 200