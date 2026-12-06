import bentoml

# 將 Chapter 8 匯出的 saved_model 匯入 BentoML Model Store
bento_model = bentoml.mlflow.import_model(
    name="music_genre_classifier",
    model_uri="./saved_model",
)

print(f"模型已成功匯入 BentoML：{bento_model.tag}")