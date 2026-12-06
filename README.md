
# CodeGuard CI

## №29 жоба

CI/CD конвейерінде статикалық код талдауын
автоматтандыру жүйесін әзірлеу.

## Жобаның мақсаты

Бағдарламалық кодтағы қателер мен қауіпсіздік
осалдықтарын автоматты анықтау, талдау нәтижелерін
сақтау және CI/CD конвейерін басқару.

## Қолданылған технологиялар

- Python 3.12
- FastAPI
- React
- Vite
- SQLite
- Ruff
- Bandit
- Semgrep
- Docker Compose
- Nginx
- GitHub Actions
- GitHub REST API

## Негізгі функциялары

- Автоматты статикалық код талдау
- Quality Gate механизмі
- Қауіпсіздік осалдықтарын анықтау
- JSON форматында есеп жасау
- Талдау тарихын SQLite дерекқорында сақтау
- Интерактивті Dashboard
- GitHub Actions нәтижелерін көрсету
- Автоматты Build және тестілік Deploy
- Smoke Test арқылы жүйені тексеру

## Жүйені іске қосу

Docker Desktop бағдарламасын іске қосыңыз.

Жоба папкасында орындаңыз:

```bash
docker compose up --build -d
```

## Мекенжайлар

- Frontend: http://127.0.0.1:5173
- Backend: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs

## GitHub интеграциясы

GitHub нәтижелерін авторизация арқылы алу үшін
жобаның негізгі папкасында .env файлын жасаңыз.

GITHUB_TOKEN=YOUR_TOKEN_HERE

Токенге Actions Read-only рұқсаты жеткілікті.
Токенді репозиторийге жүктеуге болмайды.

## CI/CD кезеңдері

1. Static Code Analysis
2. Quality Gate
3. Build Frontend
4. Docker Deploy
5. Smoke Test

## Тестілеу

- Safe code: PASSED, 0 findings
- Vulnerable code: FAILED, 6 findings

Quality Gate тексеруден өтпеген жағдайда
Build және Deploy кезеңдері орындалмайды.

## Шектеулер

Жергілікті Scanner демонстрациялық Python
файлдарын талдайды.

GitHub Actions Backend кодын және таңдалған
демонстрациялық файлдарды тексереді.

Deploy GitHub Actions уақытша тестілік
ортасында орындалады.

## Қорытынды

CodeGuard CI бағдарламалық код сапасын бақылауға,
қауіпсіздік мәселелерін ерте анықтауға және
CI/CD процестерін автоматтандыруға мүмкіндік береді.
