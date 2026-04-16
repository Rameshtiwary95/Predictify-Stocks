# Stock Price Prediction Project Viva Notes

## 1. Project Title
Production-Level Stock Intelligence Dashboard Using Machine Learning and Deep Learning

## 2. One-Line Introduction
This project predicts future stock prices and trading signals by combining technical indicators, machine learning models, deep learning with LSTM, anomaly detection, and clustering inside an interactive Streamlit dashboard.

## 3. Problem Statement
Stock market prices are highly dynamic and influenced by many factors. Manual analysis is time-consuming, so this project aims to build a smart system that can:

- collect stock data,
- preprocess and engineer useful features,
- compare multiple prediction models,
- generate buy/hold/sell signals,
- visualize trends for easy decision-making.

## 4. Objective of the Project
- Predict the next closing price of a stock.
- Compare multiple ML models and choose the best one.
- Use LSTM for time-series based deep learning prediction.
- Predict Buy, Hold, or Sell signals using classification.
- Detect anomalies like sudden spikes or unusual movements.
- Group similar stocks using clustering.
- Provide everything in a user-friendly Streamlit dashboard.

## 5. Why This Project Is Important
- Stock data is sequential and complex, so it is a good real-world ML problem.
- It shows both regression and classification.
- It combines classical ML, deep learning, and unsupervised learning in one system.
- It is useful for academic demonstration because it covers end-to-end pipeline design.

## 6. Technology Stack
- Python
- Streamlit
- Pandas
- NumPy
- scikit-learn
- TensorFlow / Keras
- yfinance
- Matplotlib

## 7. Project Structure
- `data/`:
  Handles data loading, cleaning, preprocessing, and feature engineering.
- `models/`:
  Contains classical ML models, LSTM, clustering, and anomaly detection logic.
- `utils/`:
  Contains evaluation, storage, and visualization helper functions.
- `main.py`:
  Main Streamlit dashboard logic.
- `app.py`:
  Entry point that launches the Streamlit application correctly.

## 8. Data Source
The project supports two input methods:

- `yfinance` for live or historical stock market data
- CSV upload for offline or custom datasets

Important columns used:
- `Date`
- `Open`
- `High`
- `Low`
- `Close`
- `Volume`

## 9. Data Preprocessing Steps
- Loaded stock market data from `yfinance` or CSV.
- Standardized column names and formats.
- Converted date column into proper datetime format.
- Removed duplicate dates.
- Handled missing values using forward fill and backward fill.
- Replaced infinite values with null and cleaned them.
- Prepared a clean dataset for both regression and classification.

## 10. Feature Engineering
The project creates technical indicators and lag-based features so the models can learn market behavior better.

Main engineered features:
- Moving Average: `MA_5`, `MA_10`, `MA_20`, `MA_50`
- Exponential Moving Average: `EMA_12`, `EMA_26`
- RSI: `RSI_14`
- MACD: `EMA_12 - EMA_26`
- MACD Signal line
- Daily return
- Volume change
- Volatility over 5 and 10 days
- High-low spread
- Open-close spread
- Previous day lag features for close and volume
- Day of week, month, and quarter

## 11. Meaning of Important Indicators
### Moving Average
It smooths price fluctuations and helps identify trend direction.

### Exponential Moving Average
It gives more weight to recent prices, so it reacts faster than moving average.

### RSI
Relative Strength Index measures momentum. It usually ranges from 0 to 100.
- Above 70 may indicate overbought condition.
- Below 30 may indicate oversold condition.

### MACD
MACD is used to identify momentum and trend reversals.
- Positive MACD often suggests upward momentum.
- Negative MACD may suggest downward momentum.

## 12. Machine Learning Models Used
For price prediction, the following regression models are implemented:

- Linear Regression
- Decision Tree Regressor
- Random Forest Regressor
- K-Nearest Neighbors Regressor
- Support Vector Machine Regressor

## 13. Why Multiple Models Were Compared
Different models capture different patterns:

- Linear Regression works well for simple linear relationships.
- Decision Tree captures non-linear patterns.
- Random Forest improves stability by combining many trees.
- KNN predicts based on similarity with nearby observations.
- SVM works well in complex high-dimensional spaces.

Comparing multiple models improves reliability and helps select the best performer.

## 14. Deep Learning Model
An LSTM model is also used for time-series prediction.

Why LSTM?
- LSTM is designed for sequential data.
- It remembers useful past information for longer periods.
- It is better suited than normal neural networks for stock time series.

LSTM pipeline:
- close prices are scaled using `MinMaxScaler`
- sequences are created using a lookback window
- LSTM learns patterns from past observations
- model predicts future closing prices recursively

## 15. Classification Feature
The project does not only predict price, it also predicts trading action:

- `BUY`
- `HOLD`
- `SELL`

Classification models used:
- Logistic Regression
- Random Forest Classifier

How signal is created:
- If future return is greater than threshold, label is `BUY`
- If future return is less than negative threshold, label is `SELL`
- Otherwise label is `HOLD`

## 16. Advanced Analytics
### Anomaly Detection
Isolation Forest is used to detect sudden abnormal price or volume behavior.

Use case:
- identifies price spikes
- identifies unusual market movement
- helps understand risk events

### Clustering
K-Means clustering groups similar stocks based on:
- mean return
- volatility
- average volume
- RSI
- MACD
- momentum
- drawdown

This helps compare the selected stock with peer stocks.

## 17. Evaluation Metrics
### For Regression
- MAE: Mean Absolute Error
- RMSE: Root Mean Squared Error
- R2 Score

Why RMSE is important:
- It penalizes larger errors more strongly.
- Lower RMSE means better prediction quality.

### For Classification
- Accuracy
- F1-score

Why F1-score is important:
- It balances precision and recall.
- It is useful when class distribution is not perfectly balanced.

## 18. How the Best Model Is Selected
- All regression models are trained on historical data.
- Their MAE, RMSE, and R2 are compared.
- The model with the lowest RMSE is treated as the best regression model.
- For classification, the best model is selected using F1-score and accuracy.

## 19. Dashboard Features
The Streamlit dashboard includes:

- stock symbol selection
- data source selection
- CSV upload option
- date range selection
- LSTM enable/disable option
- forecast horizon selection
- price trend charts
- actual vs predicted graphs
- model comparison tables
- buy/hold/sell output
- anomaly detection visualization
- clustering visualization
- download buttons for processed data and results
- history snapshot saving

## 20. Workflow of the Project
1. Load historical stock data.
2. Clean and preprocess the dataset.
3. Generate technical indicators and lag features.
4. Create regression target and classification labels.
5. Train multiple regression models.
6. Train classification models.
7. Optionally train LSTM on time-series sequences.
8. Evaluate all models using standard metrics.
9. Detect anomalies and perform clustering.
10. Show results in Streamlit dashboard.

## 21. Why This Project Can Be Called Production-Level
- Modular structure instead of single-file code
- Reusable functions
- Supports both live and offline data
- Clear model comparison
- Error handling for missing or invalid data
- Downloadable outputs
- Extendable architecture
- Better separation of data, models, and UI layers

## 22. Key Strengths
- End-to-end ML lifecycle covered
- Supports regression, classification, deep learning, and unsupervised learning
- Easy to explain visually in viva
- Practical and scalable structure
- Interactive dashboard improves usability

## 23. Limitations
- Stock market is affected by news, sentiment, and macroeconomic events, which are not included here.
- Predictions are based mainly on historical price and volume patterns.
- LSTM performance depends on data size and training quality.
- Financial markets are noisy, so prediction can never be 100 percent accurate.

## 24. Future Scope
- Add sentiment analysis using finance news or social media
- Add more advanced models like XGBoost or GRU
- Add portfolio optimization
- Add real-time alerts
- Add database support for large-scale tracking
- Add deployment on cloud platforms

## 25. Viva-Friendly Explanation of Each Module
### `data/data_loader.py`
This file handles data collection from `yfinance` or CSV, standardizes columns, cleans missing values, and creates all technical indicators used in model training.

### `models/classical.py`
This file contains classical ML models for price prediction and buy/sell classification.

### `models/deep_learning.py`
This file contains the LSTM model used for sequence-based forecasting.

### `models/unsupervised.py`
This file contains anomaly detection and K-Means clustering.

### `utils/evaluation.py`
This file calculates performance metrics like RMSE, MAE, accuracy, and F1-score.

### `utils/visualization.py`
This file creates graphs for trend analysis, model comparison, forecast, anomalies, and clustering.

### `main.py`
This file connects backend logic to the Streamlit dashboard.

## 26. Common Viva Questions with Ready Answers
### Q1. Why did you choose stock prediction as your project?
Because it is a practical real-world problem that involves time-series analysis, machine learning, and decision support. It also allows comparison of different model types in one project.

### Q2. Why did you use feature engineering?
Raw close price alone is not enough. Technical indicators like MA, EMA, RSI, and MACD help the model understand trend, momentum, and volatility.

### Q3. Why did you use multiple models instead of one?
No single model performs best on all datasets. Comparing multiple models helps select the most suitable one based on objective metrics.

### Q4. Why is LSTM used here?
LSTM is specially designed for sequential data. It can remember past patterns over time and is therefore suitable for stock time-series forecasting.

### Q5. What is the difference between regression and classification in your project?
Regression predicts the numeric next closing price, while classification predicts the action label such as buy, hold, or sell.

### Q6. Why did you use RMSE?
RMSE is a strong regression metric because it gives higher penalty to large prediction errors, which is important in stock prediction.

### Q7. Why did you use F1-score for classification?
F1-score is useful because it balances precision and recall, especially when all classes are not equally distributed.

### Q8. What is anomaly detection in your project?
Anomaly detection identifies unusual price or volume behavior that does not fit normal market patterns. This helps highlight risky or exceptional events.

### Q9. What is clustering doing in this project?
Clustering groups stocks with similar market characteristics such as returns and volatility, helping users compare the selected stock with similar stocks.

### Q10. Can this model guarantee profit?
No. This system is an analytical tool, not a guaranteed profit engine. Stock markets are uncertain and affected by many external factors.

### Q11. What are the limitations of your model?
The model mainly uses historical OHLCV data and technical indicators. It does not directly use news, company fundamentals, or market sentiment.

### Q12. Why is this project suitable as a final-year project?
Because it demonstrates full pipeline design, multiple model comparison, deep learning, unsupervised learning, visualization, modular coding, and practical UI deployment.

## 27. Short Viva Opening Script
My project is a production-level stock intelligence dashboard built using Python, Streamlit, machine learning, and deep learning. It takes stock market data from yfinance or CSV, performs preprocessing and feature engineering using indicators like MA, EMA, RSI, and MACD, then compares multiple regression models to predict future prices. It also includes an LSTM model for time-series learning, a classification module for buy/hold/sell prediction, anomaly detection for unusual movements, and K-Means clustering for grouping similar stocks. The final output is shown in an interactive dashboard with graphs, tables, and downloadable results.

## 28. Short Answer If Examiner Asks "What Is Your Main Contribution?"
My main contribution is integrating multiple AI techniques in one modular system: classical ML for regression, classification for trading signals, LSTM for deep learning based forecasting, anomaly detection for unusual events, and clustering for comparative stock analysis, all inside a user-friendly Streamlit dashboard.

## 29. Short Answer If Examiner Asks "What Makes It Better Than a Basic Project?"
This is better than a basic project because it is modular, supports multiple models, includes deep learning, provides advanced analytics like clustering and anomaly detection, and offers a dashboard for live interaction and result downloads.

## 30. Demo Flow for Presentation
1. Open the Streamlit dashboard.
2. Select a stock ticker like `AAPL`.
3. Show historical trend and indicators.
4. Explain feature engineering columns.
5. Show regression model comparison table.
6. Explain which model is best and why.
7. Open LSTM tab and explain sequence learning.
8. Open Buy/Sell tab and explain classification.
9. Open Advanced Analytics tab and explain anomaly detection and clustering.
10. Show downloads and saved history.

## 31. Final Conclusion
This project demonstrates how machine learning and deep learning can be used together for stock market analysis. It goes beyond simple next-day prediction by including classification, advanced analytics, modular architecture, and dashboard-based visualization. Hence, it is suitable for both academic presentation and practical demonstration.

## 32. Last-Minute Revision Keywords
`yfinance`, `CSV`, `preprocessing`, `feature engineering`, `MA`, `EMA`, `RSI`, `MACD`, `regression`, `classification`, `LSTM`, `RMSE`, `F1-score`, `Isolation Forest`, `K-Means`, `Streamlit`, `modular architecture`
