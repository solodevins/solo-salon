# SOLO · Стрижки в Самаре

[Открыть сайт](https://solodevins.github.io/solo-salon/) · [Открыть Telegram-бота](https://t.me/salonso1o_bot)

SOLO подбирает стрижки по длине волос, залу и бюджету. Напишите **«женские короткие до 900»**, чтобы увидеть пикси и боб. Откройте карточку, сравните фотографии и посмотрите график мастера.

<p>
  <img src="docs/images/1.jpg" width="23%" alt="Кроп">
  <img src="docs/images/5.jpg" width="23%" alt="Пикси">
  <img src="docs/images/6.jpg" width="23%" alt="Боб">
  <img src="docs/images/7.jpg" width="23%" alt="Каре">
</p>

В каталоге 10 стрижек и 4 профиля мастеров. Цены, графики и профили демонстрационные. В разделе «Запись» указан телефон справочной.

## Быстрый запуск

Сайт работает в браузере без установки. Для локальной копии скачайте [ZIP с GitHub](https://github.com/solodevins/solo-salon/archive/refs/heads/main.zip), распакуйте и откройте `docs/index.html`. Сохраните рядом `dialog.js` и каталог `images`.

Если установлен Git, проект можно клонировать.

```sh
git clone https://github.com/solodevins/solo-salon.git
cd solo-salon
```

## Собственный Telegram-бот

1. Установите [Node.js 24](https://nodejs.org/) и откройте терминал в корне проекта. Достаточно встроенных модулей Node.js.
2. Создайте бота командой `/newbot` в [@BotFather](https://t.me/BotFather). Скопируйте токен.
3. Выполните команды для своей системы. Вставьте токен в скрытый запрос ввода.

**PowerShell 7**

```powershell
$env:BOT_TOKEN = Read-Host "Telegram token" -MaskInput
node telegram.js
```

**Bash**

```bash
read -rsp 'Telegram token: ' BOT_TOKEN
export BOT_TOKEN
node telegram.js
```

4. Откройте личный чат со своим ботом и отправьте `/start`. Команды `/find`, `/masters`, `/book` и `/map` открывают подбор, мастеров, запись и карту.
5. Для остановки нажмите Ctrl+C и закройте терминал.

Бот принимает обновления через long polling. Для каждого токена запускайте один процесс. Для круглосуточной работы нужен постоянно включённый компьютер или сервер. Храните токен в окружении процесса и исключите его из опубликованных файлов.

## Проверка

```sh
node test.js
```

Тесты проверяют оба зала, данные мастеров, отправку карточек с имитацией Telegram API, резервный текстовый ответ и ограничения цены. После строки `OK` выводится время серий по 1000 запросов в миллисекундах.

## Публикация через GitHub Pages

В своей копии репозитория откройте **Settings → Pages → Build and deployment**. Выберите **Deploy from a branch**, ветку **main** и папку **/docs**, затем нажмите **Save**. Изменения в этой папке публикуются после отправки в ветку main. [Документация GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Как изменить каталог

- `docs/dialog.js` — общие правила подбора, цены, мастера, контакты и адрес. Первые пять стрижек относятся к мужскому залу, следующие пять к женскому.
- `docs/images/0.jpg` … `9.jpg` — фотографии по порядку записей. Файл `10.jpg` содержит интерьер.
- `docs/index.html` — интерфейс сайта и ссылка на бота.
- `cards.js` — подписи и кнопки Telegram.
- `telegram.js` — получение сообщений, отправка и обновление карточек.

После изменения данных перезапустите процесс бота. Для обновления сайта отправьте изменения на GitHub.
