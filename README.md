# IPS UI tests

Playwright-тесты Dashboard учебного симулятора помпы. Проверяют показание и категорию глюкозы, а также увеличение счётчика тревог ровно на одну. У каждого сценария собственная помпа.

## Запуск в рабочей среде

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -v --alluredir allure-results --clean-alluredir
```

Фикстура запускает Chromium в headless-режиме. Если среда уже предоставляет Chromium, его путь можно передать в `IPS_CHROMIUM_EXECUTABLE`. При необходимости `IPS_TEST_PROXY` задаёт прокси браузера.

## Allure Report

Скачай готовый `allure-report/index.html` и открой в браузере. Для повторной генерации нужны Node.js и Java.

```bash
ALLURE_NO_ANALYTICS=true npx --yes allure-commandline@2.46.2 generate \
  --single-file --lang ru --output allure-report-rebuilt allure-results
```

Страница и меню обновляются независимо. После смены помпы тест перечитывает страницу с уже сохранённым ID, чтобы предыдущий счётчик не попал в проверку. Пороги уведомления 4.5 и 10.0 берутся из настроек учебного симулятора.

[Тестируемый Dashboard](https://ips.alexgallax-edu.ru/dashboard)
