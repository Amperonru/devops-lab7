# Лабораторная работа №7: автоматизация сборки и тестирования

Проект основан на ЛР6. Backend - FastAPI и PostgreSQL. GitHub Actions проверяет
изменения перед слиянием, выполняет полный набор тестов после push в `main`,
затем собирает и публикует Docker-образ.

## Рабочие процессы

| Файл | Событие | Результат |
| --- | --- | --- |
| `.github/workflows/regression.yml` | PR в `main`: открытие, обновление, повторное открытие | 5 регрессионных тестов `tests/test_user.py` |
| `.github/workflows/tests.yml` | push в `main` | Все 15 тестов из `tests/` |
| `.github/workflows/build-and-delivery.yml` | Успешное завершение `Full tests` для push в `main` | Образ `DOCKERHUB_USERNAME/my-app:latest` в Docker Hub |

Build and Delivery получает тот же commit SHA, который прошёл Full tests.
Контекст сборки - `backend/`, где находится Dockerfile из ЛР6.

## Локальная проверка в WSL

Нужны Python 3.12 и запущенный Docker Desktop с интеграцией WSL.

```bash
cd ~/Lab7/lab7
uv venv --python /usr/bin/python3 .venv
uv pip install --python .venv/bin/python -e ./backend -r requirements-test.txt
docker compose -p devops-lab7 -f compose.test.yml up -d --wait
.venv/bin/python -m pytest tests/test_user.py -v
.venv/bin/python -m pytest tests/ -v
docker build -t devops-lab7-backend:local ./backend
```

Если окружение `.venv` уже подготовлено, повторно создавать его не нужно.
Тестовая PostgreSQL доступна на `127.0.0.1:5547`. База `devopslab7_test`
изолирована от данных ЛР6 и хранится в памяти контейнера. Каждый тест
пересоздаёт таблицы в этой базе. Другое подключение можно задать переменными
`TEST_DB_ADDR`, `TEST_DB_PORT`, `TEST_DB_USER`, `TEST_DB_PASSWORD`, `TEST_DB_NAME`;
имя тестовой базы должно заканчиваться на `_test`.

## Адаптация тестов ЛР4

В ЛР4 проверялся `/api/v1/user` с email. В ЛР6 API использует `/api/v1/users`,
ID и поля `name`, `age`, `male`. Регрессионные тесты перенесены на новый API:

- получение существующего и отсутствующего пользователя;
- создание пользователя с проверкой сохранённых полей;
- изменение данных, включая `age=0` и `male=false`;
- удаление пользователя с проверкой его отсутствия.

Полный набор также проверяет список пользователей, невалидные данные,
значение `male` по умолчанию, частичное обновление и операции с отсутствующим ID.
Все тесты работают с настоящей PostgreSQL.

## Настройки GitHub

Репозиторий: https://github.com/Amperonru/devops-lab7

В Settings -> Secrets and variables -> Actions:

- Variables: `DOCKERHUB_USERNAME` - логин Docker Hub.
- Secrets: `DOCKERHUB_TOKEN` - токен Docker Hub с правами Read & Write.

Для `main` требуется успешная проверка `Regression test`. Защита применяется
и к администратору репозитория. Ошибка теста блокирует слияние, но не закрывает PR.

## Проверка готового образа

После успешной публикации подставить логин Docker Hub:

```bash
docker pull YOUR_DOCKERHUB_USERNAME/my-app:latest
docker run -d --name devops-lab7-api \
  --network devops-lab7_default \
  -p 127.0.0.1:8087:8080 \
  -e DB_ADDR=test-db -e DB_PORT=5432 \
  -e DB_USER=postgres -e DB_PASSWORD=postgres \
  -e DB_NAME=devopslab7_test \
  YOUR_DOCKERHUB_USERNAME/my-app:latest
curl --fail http://127.0.0.1:8087/api/v1/users/
```

Имя `devops-lab7-api` должно быть свободно. Локально собранный образ можно
запустить той же командой, заменив имя образа на `devops-lab7-backend:local`.
Документация API: http://localhost:8087/docs

## Демонстрация регрессии

1. Создать ветку `dev` от `main`.
2. В `backend/src/user_backend/__main__.py` добавить приложению понятный заголовок
   `title="User backend API"` - это полезное изменение, которое останется после исправления.
3. В `get_user` файла `backend/src/user_backend/routers/user.py` намеренно заменить
   `name=user.name` на `name="BROKEN"`.
4. Отправить ветку и открыть PR в `main`: Regression test должен упасть,
   а слияние - заблокироваться.
5. Закрыть PR. Вернуть `name=user.name`, сохранить изменение заголовка приложения,
   отправить исправление и открыть новый PR.
6. Проверить успешное завершение Regression test и разрешение слияния.
7. После слияния проверить Full tests, Build and Delivery и образ Docker Hub.

## Материалы для отчёта

- Три файла workflow и объяснение событий запуска.
- Успешный запуск Full tests и Build and Delivery в GitHub Actions.
- Образ `my-app:latest` в Docker Hub и работающий контейнер.
- Настройка обязательной проверки Regression test для `main`.
- Первый PR: тест не прошёл, слияние заблокировано.
- Второй PR: тест прошёл, слияние разрешено.

Локальные протоколы проверок сохраняются отдельно от исходного кода.
