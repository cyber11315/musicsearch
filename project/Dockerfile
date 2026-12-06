FROM python:3.10-slim

WORKDIR /app

# 安裝模型運行所需套件
RUN pip install --no-cache-dir mlflow scikit-learn pandas numpy skops

# 將訓練好的 MLflow 模型複製進容器
COPY saved_model /app/saved_model

# 開放容器內部 5001 Port
EXPOSE 5001

# 啟動 MLflow 推論服務
CMD ["mlflow", "models", "serve", "-m", "/app/saved_model", "-p", "5001", "--host", "0.0.0.0", "--env-manager=local"]