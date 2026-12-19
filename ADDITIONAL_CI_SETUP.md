# Дополнительная настройка CI для Click Info Plugin

Этот пакет добавляет расширение CI к существующему репозиторию `kdaria-26/click_info_plugin_ci`.

## Что добавляется

- `quality.yml`: проверка форматирования Black, стиля Flake8 и типов Mypy при push и pull request.
- `format.yml`: ручной запуск Black с автоматическим коммитом изменений.
- `release.yml`: запуск по тегу `v*`, создание GitHub Release и упаковка ZIP через `qgis-plugin-ci`.
- `translations.yml`: условная синхронизация Transifex, если в репозитории настроен `.tx/config` и добавлен секрет `TX_TOKEN`.
- `notify.yml`: сообщение в Telegram, если один из расширенных workflow завершился ошибкой.

## Размещение файлов

Скопируйте содержимое пакета в корень репозитория GitHub. Каталог `.github/workflows` должен объединиться с существующим, не удаляя `tests.yml`.

Исходный каталог плагина в этом репозитории: `click_info_plugin_ci/click_info_plugin/`. Настройки Black, Flake8, Mypy и qgis-plugin-ci уже учитывают этот путь.

## Первое применение Black

1. Откройте вкладку Actions.
2. Выберите workflow `Format Python Code`.
3. Нажмите `Run workflow`.
4. После его успешного завершения проверьте, что в репозитории появился коммит с форматированием.
5. Затем откройте `Quality Checks` и убедитесь, что Black, Flake8 и Mypy завершились успешно.

В настройках репозитория в разделе Settings → Actions → General проверьте, что GitHub Actions разрешено создавать и отправлять изменения в репозиторий. Для workflow форматирования и перевода используется `contents: write`.

## Настройка публикации

1. Проверьте `click_info_plugin_ci/click_info_plugin/metadata.txt`. Версия `version=` должна совпадать с версией git-тега без начальной буквы `v`.
2. Добавьте в `metadata.txt` поля `repository=` и `tracker=`. Пример есть в `metadata.txt.example`.
3. Убедитесь, что `setup.cfg` находится в корне репозитория, а `plugin_path = click_info_plugin_ci/click_info_plugin`.
4. Создайте git-тег, совпадающий с версией в `metadata.txt`, например `v1.0.0`, и отправьте его в GitHub.
5. Workflow создаст GitHub Release, затем `qgis-plugin-ci` упакует каталог плагина и приложит ZIP-архив и файл индекса репозитория к релизу.

Для публикации также в официальном репозитории QGIS добавьте секрет репозитория `QGIS_PLUGIN_TOKEN` с токеном от plugins.qgis.org. Без него workflow опубликует архив в GitHub Release, но не будет пытаться загружать плагин в официальный каталог QGIS.

## Настройка Transifex

Автоматизация переводов намеренно пропускается, пока в репозитории нет `.tx/config`. Для включения:

1. Создайте проект на Transifex.
2. Пометьте пользовательские строки плагина для перевода через механизм `tr()` / Qt Linguist и подготовьте исходный файл перевода.
3. Инициализируйте конфигурацию Transifex (`tx init`, затем настройте ресурс через `tx add`) и добавьте `.tx/config` в репозиторий.
4. В Settings → Secrets and variables → Actions создайте секрет `TX_TOKEN`.
5. Запустите `Transifex Sync` вручную либо внесите изменение в каталог плагина. Workflow отправит исходные строки и загрузит доступные переводы.

Пока проект и ресурс Transifex не созданы, этот пункт считается подготовленным, но не активированным.

## Настройка Telegram

1. Создайте Telegram-бота через `@BotFather` и получите bot token.
2. Узнайте chat ID чата, в который бот должен отправлять уведомления. Добавьте бота в этот чат и при необходимости отправьте ему сообщение.
3. В Settings → Secrets and variables → Actions добавьте два секрета:
   - `TELEGRAM_BOT_TOKEN` — токен бота;
   - `TELEGRAM_CHAT_ID` — ID чата.
4. После этого `Notify on Failed Workflows` будет отправлять сообщение при неудачном завершении `Quality Checks`, `Release Plugin` или `Transifex Sync`.

## Секреты

| Секрет | Обязателен | Для чего нужен |
|---|---|---|
| `GITHUB_TOKEN` | Создаётся GitHub автоматически | Создание релиза и загрузка ZIP в GitHub Release |
| `QGIS_PLUGIN_TOKEN` | Нет | Дополнительная публикация в официальный каталог QGIS |
| `TX_TOKEN` | Нет, пока не настроен Transifex | Синхронизация переводов |
| `TELEGRAM_BOT_TOKEN` | Нет | Отправка уведомлений Telegram |
| `TELEGRAM_CHAT_ID` | Нет | Получатель уведомлений Telegram |

Не вставляйте токены непосредственно в YAML-файлы или исходный код. Используйте только GitHub Secrets.
