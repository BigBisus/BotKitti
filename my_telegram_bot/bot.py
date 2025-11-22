import os
import requests
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv  # Добавьте эту строку

# Загружаем переменные из .env файла
load_dotenv()

# Получение токенов из переменных окружения
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TENOR_API_KEY = os.getenv('TENOR_API_KEY')

# Проверка наличия токенов
if not TELEGRAM_BOT_TOKEN or not TENOR_API_KEY:
    raise ValueError("Не установлены TELEGRAM_BOT_TOKEN или TENOR_API_KEY")



async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    welcome_text = """
🐱 Привет! Я бот с милыми котиками!

Доступные команды:
/cat - Получить случайного котика
/help - Помощь
    """
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📖 Помощь по боту:

/cat - Отправить случайную гифку с котиком
/help - Показать это сообщение

Бот использует API Tenor для поиска гифок с котиками.
    """
    await update.message.reply_text(help_text)


async def cat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /cat - отправляет случайную гифку котика"""
    try:
        # Отправляем сообщение о загрузке
        loading_message = await update.message.reply_text("🔍 Ищу котика...")

        # Получаем случайную гифку с котиком
        gif_url = get_random_cat_gif()

        if gif_url:
            # Удаляем сообщение о загрузке
            await loading_message.delete()

            # Отправляем гифку
            await update.message.reply_animation(
                animation=gif_url,
                caption="🐱 Вот ваш случайный котик! 🐾"
            )
        else:
            await loading_message.edit_text("😿 Не удалось найти котика. Попробуйте позже!")

    except Exception as e:
        await update.message.reply_text("😿 Произошла ошибка при поиске котика!")


def get_random_cat_gif():
    """Получает случайную гифку с котиком из Tenor API"""
    try:
        # Ключевые слова для поиска котиков
        search_terms = ["cat", "kitten", "funny cat", "cute cat", "cat gif"]
        search_term = random.choice(search_terms)

        # Параметры запроса к Tenor API
        params = {
            'key': TENOR_API_KEY,
            'q': search_term,
            'limit': 20,  # Количество результатов
            'media_filter': 'minimal',  # Только GIF
            'contentfilter': 'high',  # Фильтр контента
            'random': True  # Случайный порядок
        }

        # Выполняем запрос к Tenor API
        response = requests.get(
            'https://tenor.googleapis.com/v2/search',
            params=params,
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            results = data.get('results', [])

            if results:
                # Выбираем случайный результат
                random_result = random.choice(results)
                # Получаем URL медиа
                media_formats = random_result.get('media_formats', {})
                gif_url = media_formats.get('gif', {}).get('url')

                return gif_url

        return None

    except Exception as e:
        print(f"Ошибка при получении гифки: {e}")
        return None


def main():
    """Основная функция для запуска бота"""
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("cat", cat_command))

    # Запускаем бота
    print("Бот запущен...")
    application.run_polling()


if __name__ == "__main__":
    main()