import os
import shutil
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.models import infer_signature
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

# 1. 讀取並清洗資料集
df = pd.read_csv("dataset.csv")  # 若 dataset.csv 在上一層請改為 "../dataset.csv"
features = ["danceability", "energy", "valence", "tempo"]

# 自動偵測曲風欄位名稱（支援 track_genre 或 genre）
if "track_genre" in df.columns:
    target = "track_genre"
elif "genre" in df.columns:
    target = "genre"
else:
    raise ValueError(f"找不到曲風欄位！目前 CSV 包含的欄位有：{list(df.columns)}")

df = df.dropna(subset=features + [target]).drop_duplicates(subset=["track_id"])

# 篩選樣本數較充足的前 5 大曲風（提升分類準確度與訓練速度）
top_genres = df[target].value_counts().nlargest(5).index
df = df[df[target].isin(top_genres)]

X = df[features].astype("float64")
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. 設定 MLflow 實驗名稱
mlflow.set_experiment("Music_Genre_Classification")

params = {
    "n_estimators": 100,
    "max_depth": 10,
    "random_state": 42
}

with mlflow.start_run(run_name="RandomForest_Baseline"):
    # 訓練模型
    clf = RandomForestClassifier(**params)
    clf.fit(X_train, y_train)

    # 預測與計算指標
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average="weighted")

    # 3. 記錄參數與指標 (MLflow Tracking)
    mlflow.log_params(params)
    mlflow.log_metric("accuracy", round(acc, 4))
    mlflow.log_metric("f1_weighted", round(f1, 4))

    # 4. 推斷並綁定模型簽章 (MLflow Signature)
    signature = infer_signature(X_train, clf.predict(X_train))
    input_example = X_train.iloc[:2]

    mlflow.sklearn.log_model(
        sk_model=clf,
        artifact_path="music_classifier",
        signature=signature,
        input_example=input_example,
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )

    # 5. 同步匯出一份乾淨的模型目錄供 Docker 打包使用
    export_path = "saved_model"
    if os.path.exists(export_path):
        shutil.rmtree(export_path)
    mlflow.sklearn.save_model(
        sk_model=clf,
        path=export_path,
        signature=signature,
        input_example=input_example,
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )
    
    print(f"訓練完成！Accuracy: {acc:.4f}, F1: {f1:.4f}")