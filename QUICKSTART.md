# Quick Start Guide

## ✅ Установка завершена!

Все зависимости установлены и проект готов к использованию.

## 🚀 Быстрый старт

### 1. Активируйте виртуальное окружение

```bash
source .venv/bin/activate
```

### 2. Проверьте Claude Code CLI

SDK автоматически использует ваш установленный Claude Code CLI:

```bash
claude --version
# Должно показать: 2.0.x (Claude Code)
```

**API ключ не нужен** - используется ваша аутентификация Claude Code!

### 3. Запустите анализ

```bash
# Пример: анализ проекта financial-data-analyst
python reverse_agent.py \
  --project-dir ../financial-data-analyst \
  --output ./output \
  --skip-exploration

# Или с UI exploration (если есть веб-интерфейс)
python reverse_agent.py \
  --project-dir ../financial-data-analyst \
  --output ./output \
  --base-url http://localhost:3000
```

## 📋 Что получится на выходе

После анализа в директории `./output` будут созданы:

- **`app_spec.txt`** - полная спецификация приложения
- **`feature_list.json`** - комплексный набор тестовых случаев для полного покрытия
- **`analysis/code_analysis.json`** - результаты статического анализа
- **`analysis/exploration.json`** - результаты динамического анализа (если не пропущен)

## 🔧 Параметры

- `--project-dir` - путь к проекту для анализа (обязательно)
- `--output` - директория для результатов (по умолчанию: `./reversed_output`)
- `--skip-exploration` - пропустить UI exploration (только анализ кода)
- `--base-url` - URL запущенного приложения для UI exploration
- `--model` - модель Claude (по умолчанию: `claude-sonnet-4-20250514`)
- `--format` - формат feature_list: `json` или `yaml` (по умолчанию: `json`)

## 💡 Примеры

```bash
# Только анализ кода (быстро)
python reverse_agent.py --project-dir ../my-app --skip-exploration

# С конкретной моделью
python reverse_agent.py --project-dir ../my-app --model claude-opus-4-20250514

# Полный анализ с UI exploration
python reverse_agent.py --project-dir ../my-app --base-url http://localhost:3000

# Генерация в YAML формате
python reverse_agent.py --project-dir ../my-app --format yaml
```

## ❓ Troubleshooting

**Ошибка: "No module named 'claude_code_sdk'"**
```bash
source .venv/bin/activate
pip install claude-code-sdk
```

**Ошибка: "Invalid API key"**
- SDK использует системный Claude Code CLI
- Убедитесь, что Claude Code установлен: `claude --version`
- Убедитесь, что вы авторизованы в Claude Code

**Ошибка: "Claude Code CLI not found"**
```bash
npm install -g @anthropic-ai/claude-code
```

## 📚 Дополнительная информация

Полная документация: `README.md`
