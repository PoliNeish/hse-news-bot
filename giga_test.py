from gigachat import GigaChat
import os

# Вставь свой ClientSecret
GIGA_SECRET = "ZDY3ZjFmNjUtZjBmZi00MzhhLTg1NTgtM2U1NmYwNjgxYjE1OmZkYmMxZTQwLWE2N2QtNGQ0MS1hMjViLWRhNzNlOWQwNmZlNA=="

with GigaChat(credentials=GIGA_SECRET,
              scope="GIGACHAT_API_PERS",
              verify_ssl_certs=False) as giga:
    response = giga.chat("Привет! Напиши одно предложение о том, что такое искусственный интеллект.")
    print(response.choices[0].message.content)