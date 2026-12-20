# SOLO · Стрижки в Самаре

[Открыть сайт](https://solodevins.github.io/solo-salon/) · [Открыть Telegram-бота](https://t.me/salonso1o_bot)

SOLO подбирает стрижки по длине волос, залу и бюджету. Напишите **«женские короткие до 900»**, чтобы увидеть пикси и боб. Откройте карточку, сравните фотографии и посмотрите график мастера.

<p>
  <img src="docs/images/1.jpg" width="23%" alt="Кроп">
  <img src="docs/images/5.jpg" width="23%" alt="Пикси">
  <img src="docs/images/6.jpg" width="23%" alt="Боб">
  <img src="docs/images/7.jpg" width="23%" alt="Каре">
</p>

В каталоге 10 стрижек и 4 профиля мастеров. Цены, графики и профили демонстрационные. Для записи выберите филиал на [сайте «Чио Чио»](https://samara.chio-chio.ru/). [Услуги и цены](https://samara.chio-chio.ru/services) доступны отдельно.

## Запуск на компьютере

Установите [Python 3.14](https://www.python.org/downloads/). Бот и HTTP-сервер используют стандартную библиотеку. Откройте терминал в папке проекта после [скачивания ZIP](https://github.com/solodevins/solo-salon/archive/refs/heads/main.zip) или клонирования.

```sh
git clone https://github.com/solodevins/solo-salon.git
cd solo-salon
python server.py
```

Откройте [локальный сайт](http://127.0.0.1:8018/). На macOS и Linux при необходимости используйте команду `python3`. Для одновременного запуска бота откройте второй терминал в той же папке.

## Telegram

Создайте бота в [@BotFather](https://t.me/BotFather) командой `/newbot`. Введите выданный токен в защищённый запрос терминала. Храните его вне репозитория.

**PowerShell 7**

```powershell
$env:BOT_TOKEN = Read-Host "Telegram token" -MaskInput
python bot.py
```

**Bash**

```bash
read -rsp 'Telegram token: ' BOT_TOKEN
export BOT_TOKEN
python3 bot.py
```

Отправьте боту `/start`. Команды `/find`, `/masters`, `/book` и `/map` открывают подбор, мастеров, запись и карту. Для каждого токена запускайте один процесс. Для остановки нажмите Ctrl+C в соответствующем терминале.

## Проверка и публикация

`python test.py` проверяет карточки, кнопки, ссылки, фильтрацию и подменяет сетевые вызовы Telegram. Затем выводит время серий по 1000 запросов в миллисекундах.

В **Settings → Pages → Deploy from a branch** выберите **main** и **/docs**. GitHub Pages публикует браузерную версию. Для Telegram требуется постоянно работающий процесс Python.

## Структура

- `docs/dialog.py` — общий каталог, подбор, тексты и кнопки. Первые пять записей относятся к мужскому залу, следующие пять к женскому.
- `docs/ui.py` и `docs/index.html` — интерфейс браузера. Python выполняется с помощью [Brython](https://brython.info/) 3.15.1, [лицензия BSD](docs/brython-license.txt).
- `docs/images` — иллюстрации по индексам от 0 до 9, интерьер под номером 10 и аватар.
- `bot.py` — Telegram Bot API, фотографии и встроенные кнопки.
- `server.py` — сервер на 127.0.0.1, порт 8018.

После изменения каталога перезапустите бота и обновите страницу сайта. Для публикации отправьте изменения в ветку main.
