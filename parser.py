import requests
from bs4 import BeautifulSoup

# URL для теста (можно заменить на любой с hse.ru)
url = "https://spb.hse.ru/news/1139977305.html"

# Заголовки, чтобы сайт думал, что мы браузер
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Делаем запрос
response = requests.get(url, headers=headers)
print(f"Статус ответа: {response.status_code}")

# Парсим HTML
soup = BeautifulSoup(response.text, 'html.parser')

# Ищем заголовок
title_tag = soup.find('h1', class_='post-title')
if title_tag:
    title = title_tag.text.strip()
    print(f"\nЗаголовок: {title}")
else:
    print("\nЗаголовок не найден")

# Ищем картинку
# Ищем div с классом head-picture
picture_div = soup.find('div', class_='head-picture')
if picture_div:
    img_tag = picture_div.find('img')
    if img_tag:
        # Получаем атрибут src картинки
        img_src = img_tag.get('src')
        print(f"\nПуть к картинке: {img_src}")

        # Превращаем относительный путь в полный URL
        if img_src and not img_src.startswith('http'):
            # Базовый URL сайта
            base_url = 'https://spb.hse.ru'
            full_img_url = base_url + img_src
            print(f"Полный URL: {full_img_url}")
    else:
        print("\nТег img не найден внутри head-picture")
else:
    print("\nБлок head-picture не найден")