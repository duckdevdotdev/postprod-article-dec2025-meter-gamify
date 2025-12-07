import threading
import time
import schedule
from server import app
from sender import run_day_1_campaign
from voice import run_day_3_campaign
from db import init_db
from settings import logger


def run_web_server():
    # Запускаем Flask на всех интерфейсах
    app.run(host='0.0.0.0', port=5000, use_reloader=False)


def run_scheduler():
    logger.info("Планировщик запущен. Ожидание задач...")

    # Настраиваем расписание
    # В реальной жизни здесь стоит добавить проверку current_date.day == 20
    schedule.every().day.at("10:00").do(run_day_1_campaign)
    schedule.every().day.at("18:00").do(run_day_3_campaign)

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    # 1. Инициализируем БД при старте
    init_db()

    # 2. Запускаем веб-сервер для вебхуков в фоне
    server_thread = threading.Thread(target=run_web_server)
    server_thread.daemon = True  # Поток закроется вместе с основным скриптом
    server_thread.start()
    logger.info("Веб-сервер запущен в фоновом режиме.")

    # 3. Запускаем планировщик в главном потоке
    try:
        run_scheduler()
    except KeyboardInterrupt:
        logger.info("Остановка сервиса...")