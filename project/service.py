import bentoml
import pandas as pd
from pydantic import BaseModel, Field


class SongFeatures(BaseModel):
    danceability: float = Field(..., example=0.82)
    energy: float = Field(..., example=0.75)
    valence: float = Field(..., example=0.90)
    tempo: float = Field(..., example=125.0)


@bentoml.service(
    name="music_genre_service",
    traffic={"timeout": 10},
)
class MusicGenreService:
    # 綁定剛剛匯入 BentoML Model Store 的最新模型
    bento_model = bentoml.models.BentoModel("music_genre_classifier:latest")

    def __init__(self):
        # 服務啟動時載入 MLflow 模型至記憶體
        self.model = bentoml.mlflow.load_model(self.bento_model)

    @bentoml.api
    def predict(self, songs: list[SongFeatures]) -> list[str]:
        df = pd.DataFrame([song.model_dump() for song in songs])
        predictions = self.model.predict(df)
        return predictions.tolist()