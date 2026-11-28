# TellCo User Analytics
```
pip install -e ".[dev,dashboard,mlops]"
PYTHONPATH=src python run_pipeline.py data/telcom_data__2_.xlsx   # all 4 tasks -> outputs/
pytest --cov=telco_analytics
streamlit run dashboard/app.py
docker build -t telco-dashboard . && docker run -p 8501:8501 telco-dashboard
```
Tracking: `outputs/tracking/runs.csv` (and MLflow runs if mlflow is installed).
