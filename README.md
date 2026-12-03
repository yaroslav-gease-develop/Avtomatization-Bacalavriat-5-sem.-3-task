# IPS UI tests

Тесты Dashboard на Playwright. Проверяют показание глюкозы, подпись и прирост счётчика тревог. У каждого теста своя помпа.

## Запуск

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest --alluredir allure-results --clean-alluredir
```

Готовый [Allure Report](allure-report/index.html) можно скачать и открыть в браузере. Для повторной сборки нужны Node.js и Java.

```bash
ALLURE_NO_ANALYTICS=true npx --yes allure-commandline@2.46.2 generate \
  --single-file --lang ru --output allure-report-rebuilt allure-results
```

[Тестируемый Dashboard](https://ips.alexgallax-edu.ru/dashboard)
