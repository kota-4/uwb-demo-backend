# Dockerfile
# Python 3.11の軽量イメージを使用
FROM python:3.11-slim

# コンテナ内の作業ディレクトリを設定
WORKDIR /code

# 環境変数の設定（Pythonの出力バッファリングを無効化し、ログを即時出力させる）
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 依存パッケージのリストをコピーしてインストール
COPY requirements.txt /code/
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# アプリケーションのコードをコピー
# （※開発時はdocker-composeのvolumesで上書きされますが、本番用イメージを見据えて記述します）
COPY . /code/