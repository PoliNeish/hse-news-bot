import re
import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from gigachat import GigaChat

from config import BOT_TOKEN, GIGA_SECRET


def parse_article(url):
    """
    Парсит статью, возвращает заголовок, текст и URL картинки
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # 1. Ищем заголовок
        title = None
        title_tag = soup.find('h1', class_='post-title')
        if title_tag:
            title = title_tag.text.strip()

        # 2. Ищем текст статьи
        content_text = None
        content_div = soup.find('div', class_='post__content post__content_with-extra')

        if content_div:
            paragraphs = content_div.find_all('p')
            text_parts = []
            for p in paragraphs:
                if p.text.strip() and len(p.text.strip()) > 20:
                    text_parts.append(p.text.strip())

            if text_parts:
                content_text = '\n\n'.join(text_parts)
                print(f"Найдено параграфов: {len(text_parts)}")
                print(f"Длина текста: {len(content_text)} символов")

        if not content_text:
            alt_div = soup.find('div', class_=lambda x: x and 'post__content' in x)
            if alt_div:
                paragraphs = alt_div.find_all('p')
                text_parts = [p.text.strip() for p in paragraphs if p.text.strip() and len(p.text.strip()) > 20]
                if text_parts:
                    content_text = '\n\n'.join(text_parts)

        # 3. Ищем картинку
        image_url = None
        picture_div = soup.find('div', class_='head-picture')
        if picture_div:
            img_tag = picture_div.find('img')
            if img_tag:
                img_src = img_tag.get('src')
                if img_src:
                    if not img_src.startswith('http'):
                        image_url = 'https://spb.hse.ru' + img_src
                    else:
                        image_url = img_src

        return title, content_text, image_url

    except Exception as e:
        print(f"Ошибка парсинга: {e}")
        return None, None, None





def summarize_text(text, client_secret, title):
    """
    Отправляет текст в GigaChat и возвращает краткое содержание
    """
    print(f"🔵 Начинаем работу с GigaChat...")
    print(f"🔵 Длина текста для сокращения: {len(text)} символов")

    try:
        print(f"🔵 Пытаемся подключиться к GigaChat...")
        giga = GigaChat(
            credentials=client_secret,
            verify_ssl_certs=False,
            model="GigaChat",
            timeout=60,
        )

        print(f"🔵 Подключение успешно, отправляем запрос...")

        # Простой промпт без цитат и сложных тегов
        prompt = f"""Сократи текст новости до 3-4 предложений. Сохрани только самое главное: кто, что, где, когда.
Напиши просто текст, без HTML-тегов, без кавычек, без заголовков. Только суть.

Текст новости:
{text[:4000]}"""

        response = giga.chat(prompt)
        summary_text = response.choices[0].message.content.strip()

        print(f"🔵 Получен ответ от GigaChat")
        giga.close()

        return summary_text

    except Exception as e:
        print(f"🔴 Ошибка GigaChat: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я бот для сокращения новостей!\n\n"
        "Просто отправь мне ссылку на статью с сайта hse.ru,\n"
        "и я покажу заголовок и главную картинку (если получится её достать)."
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 <b>Привет! Я бот для сокращения новостей!</b>\n\n"
        "Просто отправь мне ссылку на статью с сайта hse.ru, "
        "и я покажу заголовок и главную картинку (если получится её достать).\n\n"
        "📌 <b>Пример ссылки:</b>\n"
        "https://www.hse.ru/news/life/1089248104.html"
    )

    try:
        # Открываем файл
        with open('penguin-hello.gif', 'rb') as gif:
            await update.message.reply_animation(
                animation=gif,
                caption=text,
                parse_mode='HTML'
            )
    except FileNotFoundError:
        # Если гифки нет, отправляем просто текст
        await update.message.reply_text(text, parse_mode='HTML')
    except Exception as e:
        print(f"Ошибка отправки GIF: {e}")
        await update.message.reply_text(text, parse_mode='HTML')


async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith('http'):
        await update.message.reply_text("❌ Пожалуйста, отправь ссылку, начинающуюся с http:// или https://")
        return

    await update.message.reply_text("🔍 Парсю статью...")

    title, content_text, image_url = parse_article(url)

    if not title:
        await update.message.reply_text("❌ Не удалось найти заголовок.")
        return

    if not content_text:
        await update.message.reply_text("❌ Не удалось найти текст статьи.")
        return

    # Отправляем уведомление о начале сокращения
    await update.message.reply_text("✂️ Отправляю текст в GigaChat для сокращения... Это может занять 10-20 секунд.")

    # Сокращаем текст
    summary = summarize_text(content_text, GIGA_SECRET, title)

    if summary:
        # Формируем пост: заголовок + текст
        post_text = f"<b>{title}</b>\n\n{summary}"

        # Финальный пост с ссылкой
        final_post = f"{post_text}\n\n<b>Подробнее по ссылке:</b> {url}"

        # Отправляем картинку с текстом в caption
        if image_url:
            try:
                await update.message.reply_photo(
                    photo=image_url,
                    caption=final_post,
                    parse_mode='HTML'
                )
            except Exception as e:
                print(f"Ошибка отправки с картинкой: {e}")
                # Если не получилось с картинкой, отправляем отдельно
                await update.message.reply_text(final_post, parse_mode='HTML', disable_web_page_preview=True)
                await update.message.reply_photo(photo=image_url)
        else:
            # Если картинки нет, просто отправляем текст
            await update.message.reply_text(final_post, parse_mode='HTML', disable_web_page_preview=True)
    else:
        await update.message.reply_text("❌ Не удалось сократить текст. Возможно, проблема с GigaChat.")



def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_url))

    print("🤖 Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()