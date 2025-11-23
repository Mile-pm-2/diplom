import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import pandas as pd
import time


def fetch_ria_history(start_date, end_date, keywords):
    """
    Парсит архив РИА Новости по датам.
    start_date, end_date — datetime.date()
    keywords — список ключевых слов в нижнем регистре: ['газпром', 'sber', ...]
    """

    news_list = []
    current_date = start_date
    day_counter = 0

    while current_date <= end_date:
        day_counter += 1
        date_str = current_date.strftime('%Y%m%d')
        url = f"https://ria.ru/{date_str}/"

        print(f"[{day_counter}] Загружаем: {url}")

        try:
            page = requests.get(url, timeout=10)
            page.raise_for_status()
        except Exception as e:
            print(f"Ошибка доступа к {url}: {e}")
            current_date += timedelta(days=1)
            continue

        soup = BeautifulSoup(page.text, 'html.parser')

        # РИА использует этот класс в архиве
        articles = soup.find_all('a', class_='list-item__title')

        print(f"   Найдено статей: {len(articles)}")

        # Обрабатываем каждую статью
        for a in articles:
            title = a.get_text(strip=True)
            link = a.get("href")
            title_lower = title.lower()

            # Фильтрация по ключевым словам
            if not any(k in title_lower for k in keywords):
                continue

            print(f"      * Найдена новость: {title}")

            # Пытаемся открыть новость и извлечь текст
            full_text = ""
            try:
                article_html = requests.get(link, timeout=10).text
                article_soup = BeautifulSoup(article_html, 'html.parser')
                full_text = " ".join(
                    p.get_text(strip=True)
                    for p in article_soup.find_all("p")
                )
            except Exception as e:
                print(f"        Не удалось скачать статью: {e}")

            news_list.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "title": title,
                "link": link,
                "full_text": full_text
            })

            # Пауза чтобы не прилетела бан (желательно)
            time.sleep(0.4)

        current_date += timedelta(days=1)
        time.sleep(0.2)

    print(f"\nГотово! Всего собрано новостей: {len(news_list)}")
    return news_list


# ==========================
# ПРИМЕР ИСПОЛЬЗОВАНИЯ
# ==========================
if __name__ == "__main__":
    # Диапазон дат
    start = datetime(2023, 1, 1)
    end = datetime(2023, 12, 31)

    # Ключевые слова для компании
    gazprom_keys = ["газпром", "gazprom"]

    # Парсим
    news = fetch_ria_history(start, end, gazprom_keys)

    # Сохраняем
    df = pd.DataFrame(news)
    df.to_csv("gazprom_news_history.csv", index=False, encoding="utf-8-sig")

    print("\nФайл сохранён: gazprom_news_history.csv")
