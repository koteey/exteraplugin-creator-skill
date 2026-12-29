# exteraGram Plugin Creator Skill

Скилл для Codex, который помогает читать, создавать, проверять и собирать Python-плагины exteraGram для Android. Поддерживает однофайловые `.plugin` и архивы `.elyx`.

## Установка в Windows

Нужны Git, Python 3.11+ и PyYAML. Если каталог скилла уже существует, сначала сохрани свои изменения и проверь, откуда он установлен.

```powershell
git clone https://github.com/koteey/exteraplugin-creator-skill.git "$HOME/.codex/skills/exteragram"
python -m pip install PyYAML
```

Открой новый чат Codex и попробуй запрос «$exteragram разбери приложенный .elyx и объясни, какие данные он отправляет».

## Команды из корня репозитория

```powershell
python -B scripts/read.py assets/greeting_demo.elyx
python -B scripts/read.py assets/greeting_demo.elyx --file main.py
python -B scripts/read.py assets/greeting_demo.elyx --export report.md
python -B scripts/check.py assets/hello_example.plugin assets/greeting
python -B scripts/build.py assets/greeting dist/greeting_demo.elyx
python -B scripts/validate.py dist/greeting_demo.elyx
```

Читалка и проверки не запускают код плагина. Экспорт содержит исходники, включая возможные секреты. Для сборки используй отдельную папку с релизными файлами. Статическая проверка не гарантирует совместимость с конкретной версией Android-клиента.

[Инструкции скилла](SKILL.md) · [Источники и ограничения](references/sources.md) · [Лицензия встроенного Pyflakes](scripts/pyflakes/LICENSE)
