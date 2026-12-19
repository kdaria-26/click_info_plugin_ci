# Click Info Plugin

![QGIS Plugin Tests](https://github.com/kdaria-26/click_info_plugin_ci/actions/workflows/tests.yml/badge.svg)
[![Quality Checks](https://github.com/kdaria-26/click_info_plugin_ci/actions/workflows/quality.yml/badge.svg)](https://github.com/kdaria-26/click_info_plugin_ci/actions/workflows/quality.yml)
[![Release Plugin](https://github.com/kdaria-26/click_info_plugin_ci/actions/workflows/release.yml/badge.svg)](https://github.com/kdaria-26/click_info_plugin_ci/actions/workflows/release.yml)

Плагин QGIS для получения координат точки при нажатии на карту, преобразования координат в WGS84 и получения значения первого канала активного растрового слоя.

## Возможности

- Получение координат точки.
- Преобразование координат в EPSG:4326.
- Получение значения растрового пикселя.
- Отображение маркера на карте.
- Автоматическое удаление маркера через 3 секунды.

## Тестирование

Автоматическое тестирование выполняется через GitHub Actions на QGIS 3.34.15 и QGIS 3.44.16.

Локально успешно пройдены 12 тестов. Покрытие кода составляет 91%.

Используются pytest, pytest-qgis и pytest-cov.
