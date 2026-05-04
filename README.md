# Langflow — локальная установка и первый запуск

Кратко зафиксированы шаги для **Python 3.11**, виртуального окружения `**.venv`**, установки **Langflow**, первого запуска и обхода **чёрного экрана** в браузере при русской локали.

## Требования

- **Windows 10/11** (примеры для PowerShell)
- **Python 3.11** (через [python.org](https://www.python.org/downloads/) или установленный `py` launcher)
- **Google Chrome** (или другой Chromium-браузер) для UI

## 1. Клонирование и переход в каталог проекта

```powershell
cd <путь-к-репозиторию>\langflow-cursor
```

## 2. Виртуальное окружение Python 3.11

```powershell
py -3.11 -m venv .venv
```

Активация в PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

## 3. Установка зависимостей

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Cursor / VS Code: автоактивация `.venv` в терминале

В проекте есть `**.vscode/settings.json**`: задан интерпретатор `.\.venv\Scripts\python.exe` и включена активация окружения в новых встроенных терминалах. Нужно расширение **Python** (Microsoft).

## 5. Запуск Langflow

С активированным `.venv`:

```powershell
langflow run
```

В логе появится адрес UI, по умолчанию:

- **[http://localhost:7860](http://localhost:7860)** или **[http://127.0.0.1:7860](http://127.0.0.1:7860)**

Сервер останавливается сочетанием **Ctrl+C** в том же терминале.

### Отключение анонимной телеметрии (по желанию)

```powershell
$env:DO_NOT_TRACK = "true"
langflow run
```

## 6. Первый запуск в Chrome и язык интерфейса (важно для RU-локали)

### В чём проблема

Если в системе или браузере **приоритетный язык — русский**, фронтенд Langflow может попытаться загрузить локаль `**ru`**, для которой в собранном приложении нет нужного чанка. В консоли браузера (F12 → Console) тогда бывает ошибка:

`Unknown variable dynamic import: ./locales/ru.json`

Интерфейс не монтируется — на экране **чёрный фон**. Это ограничение текущей сборки UI; подробности: [langflow#12735](https://github.com/langflow-ai/langflow/issues/12735).

### Способ A — запуск Chrome с английским языком сессии (рекомендуется)

Подставьте свой путь к `chrome.exe`, если он отличается:

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --lang=en-US http://127.0.0.1:7860/
```

Так для вкладки Langflow часто выставляется `**navigator.language**`, совместимый с доступными локалями, и UI открывается нормально.

### Способ B — принудительно English через `localStorage`

На странице Langflow откройте **F12 → Console** и выполните:

```js
localStorage.setItem("languagePreference", "en");
location.reload();
```

После этого предпочтение сохраняется для данного сайта (origin).

### Способ C — Microsoft Edge

```powershell
& "$env:ProgramFiles (x86)\Microsoft\Edge\Application\msedge.exe" --lang=en-US http://127.0.0.1:7860/
```

## 8. Что дальше

Дальше можно собирать **flow в UI**, экспортировать или вызывать через API и развивать **CLI MVP** поверх того же сценария (tools, история и т.д.).

