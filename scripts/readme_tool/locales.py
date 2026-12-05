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


COPY = {
    "zh-CN": Copy("简体中文", "快速开始", "亮点", "使用指南", "许可证", "环境要求",
                  "你会得到", "常用命令", "在仓库根目录运行", "项目插图", "安装依赖", "运行项目", "运行测试", "版本"),
    "en": Copy("English", "Quick start", "Highlights", "Documentation", "License", "Requirements",
               "What you get", "Useful commands", "Run from the repository root", "Project illustration",
               "Install dependencies", "Run the project", "Run tests", "Version"),
    "ja": Copy("日本語", "クイックスタート", "主な機能", "使い方", "ライセンス", "動作要件",
               "実行結果", "その他のコマンド", "リポジトリのルートで実行", "プロジェクトのイラスト",
               "依存関係をインストール", "プロジェクトを実行", "テストを実行", "バージョン"),
    "ko": Copy("한국어", "빠른 시작", "주요 기능", "사용 가이드", "라이선스", "실행 환경",
               "실행 결과", "기타 명령어", "저장소의 루트에서 실행", "프로젝트 일러스트",
               "의존성 설치", "프로젝트 실행", "테스트 실행", "버전"),
    "ru": Copy("Русский", "Быстрый старт", "Возможности", "Документация", "Лицензия",
               "Требования", "Результат", "Другие команды", "Запустите в корне репозитория",
               "Иллюстрация проекта", "Установить зависимости", "Запустить проект", "Запустить тесты", "Версия"),
}


def language(value: object) -> str:
    if isinstance(value, str):
        key = {"zh": "zh-CN", "zh-cn": "zh-CN"}.get(value.strip().lower(), value.strip().lower())
        if key in COPY:
            return key
    raise InputError("语言仅支持 zh-CN、en、ja、ko、ru。")
