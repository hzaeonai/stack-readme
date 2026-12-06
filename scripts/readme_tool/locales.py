from __future__ import annotations

from dataclasses import dataclass

from .source import InputError


@dataclass(frozen=True)
class Copy:
    native: str
    quick: str
    highlights: str
    docs: str
    license: str
    runtime: str
    result: str
    commands: str
    root: str
    artwork: str
    install: str
    run: str
    test: str
    version: str
    example: str


COPY = {
    "zh-CN": Copy("简体中文", "快速开始", "亮点", "使用指南", "许可证", "环境要求",
                  "你会得到", "常用命令", "在仓库根目录运行", "项目插图", "安装依赖", "运行项目", "运行测试", "版本", "使用示例"),
    "en": Copy("English", "Quick start", "Highlights", "Documentation", "License", "Requirements",
               "What you get", "Useful commands", "Run from the repository root", "Project illustration",
               "Install dependencies", "Run the project", "Run tests", "Version", "Usage example"),
    "ja": Copy("日本語", "クイックスタート", "主な機能", "使い方", "ライセンス", "動作要件",
               "実行結果", "その他のコマンド", "リポジトリのルートで実行", "プロジェクトのイラスト",
               "依存関係をインストール", "プロジェクトを実行", "テストを実行", "バージョン", "使用例"),
    "ko": Copy("한국어", "빠른 시작", "주요 기능", "사용 가이드", "라이선스", "실행 환경",
               "실행 결과", "기타 명령어", "저장소의 루트에서 실행", "프로젝트 일러스트",
               "의존성 설치", "프로젝트 실행", "테스트 실행", "버전", "사용 예시"),
    "ru": Copy("Русский", "Быстрый старт", "Возможности", "Документация", "Лицензия",
               "Требования", "Результат", "Другие команды", "Запустите в корне репозитория",
               "Иллюстрация проекта", "Установить зависимости", "Запустить проект", "Запустить тесты", "Версия", "Пример использования"),
}

# Shared UI strings for an installable Agent extension, with no host guessed.
INSTALL_COPY = {
    "zh-CN": (
        "让 Agent 安装（推荐）", "把下面这段话发给你的 Agent。",
        "先在 Agent 中打开这个项目的文件夹，或附上项目 ZIP，再发送下面这段话。",
        "请帮我安装这个项目", "到 {host}",
        "先核对安装说明和我当前的环境，保留已有配置。安装后验证是否可用，告诉我在哪里打开或怎么调用。",
        "手动安装与使用", "项目在 {manifest} 中声明：**{identifier}**。仓库未附独立许可证文件。",
    ),
    "en": (
        "Ask your agent to install it (recommended)", "Send this to your agent:",
        "Open the project folder in your agent or attach its ZIP, then send:",
        "Please install this project", " in {host}",
        "Check the installation instructions against my setup and preserve my existing settings. Verify it works and show me how to open or invoke it.",
        "Manual installation and usage", "The project declares **{identifier}** in {manifest}. No standalone license file is included.",
    ),
    "ja": (
        "エージェントにインストールを頼む（推奨）", "次の文をエージェントに送ってください。",
        "プロジェクトをエージェントで開くか ZIP を添付し、次の文を送ってください。",
        "このプロジェクトをインストールしてください", "（対象：{host}）",
        "手順と現在の環境を確認し、既存の設定を残してください。動作を確認し、開き方や呼び出し方を教えてください。",
        "手動インストールと使い方", "{manifest} で **{identifier}** が宣言されています。独立したライセンスファイルはありません。",
    ),
    "ko": (
        "에이전트에 설치 요청 (권장)", "다음 문장을 에이전트에 보내세요.",
        "프로젝트 폴더를 에이전트에서 열거나 ZIP을 첨부한 뒤 다음 문장을 보내세요.",
        "이 프로젝트를 설치해 주세요", " (대상: {host})",
        "설치 안내와 현재 환경을 확인하고 기존 설정을 유지해 주세요. 설치를 확인하고 열거나 호출하는 법을 알려 주세요.",
        "수동 설치와 사용법", "{manifest}에 **{identifier}**로 선언되어 있습니다. 별도 라이선스 파일은 없습니다.",
    ),
    "ru": (
        "Попросите агента установить проект", "Отправьте агенту этот запрос:",
        "Откройте папку проекта в агенте или приложите ZIP, затем отправьте:",
        "Установи этот проект, пожалуйста", " (среда: {host})",
        "Сверь инструкции с моим окружением и сохрани мои настройки. Проверь установку и покажи, как открыть или вызвать проект.",
        "Установка вручную и использование", "В {manifest} указана лицензия **{identifier}**. Отдельного файла лицензии нет.",
    ),
}


def language(value: object) -> str:
    if isinstance(value, str):
        key = {"zh": "zh-CN", "zh-cn": "zh-CN"}.get(value.strip().lower(), value.strip().lower())
        if key in COPY:
            return key
    raise InputError("语言仅支持 zh-CN、en、ja、ko、ru。")
