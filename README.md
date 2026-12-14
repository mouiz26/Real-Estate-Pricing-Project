# Algeria House Price Predictor (Flask + Bootstrap + scikit-learn)

## Setup & Run

1. Copy `algeria_house_prices.csv` into this folder (`algeria_house_predictor/`).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the Flask server:
   ```bash
   python app.py
   ```
   On first launch, `app.py` trains the `MLPRegressor` model from `algeria_house_prices.csv` and caches it as `model.joblib`.
4. Open `http://127.0.0.1:5000` in your browser.
