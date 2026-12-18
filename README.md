# Smart Medicine Demand Forecasting & Expiry Prediction System

A Python-based medicine inventory management system that uses Machine Learning to forecast demand and alerts users about medicine expiry — available in both terminal and GUI versions.

## Features

- **Medicine Management**: Add, view, and delete medicines with batch number tracking
- **Sales Tracking**: Record monthly sales data per medicine
- **ML-Based Demand Forecasting**: Uses scikit-learn's Linear Regression to predict next month's demand based on historical sales
- **Expiry Prediction & Alerts**: Automatically flags medicines as EXPIRED, Expiring Soon (within 30 days), or OK
- **Automatic Stock Updates**: Inventory quantity reduces automatically when sales are recorded
- **Dashboard GUI**: Tkinter-based interface with color-coded status indicators and embedded Matplotlib charts
- **Dual Interface**: Available as both a terminal (CLI) application and a graphical (GUI) application

## Tech Stack

- **Language**: Python 3
- **Database**: SQLite3
- **Machine Learning**: scikit-learn (Linear Regression)
- **Data Handling**: pandas, numpy
- **Visualization**: Matplotlib
- **GUI**: Tkinter

## Project Structure

Smart_Medicine_Demand_Forecasting/
├── app.py              # Terminal-based application
├── gui_app.py           # GUI-based application (Tkinter)
├── medicines.db          # SQLite database (auto-created on first run)
└── README.md

## How It Works

1. Add medicines with name, batch number, price, quantity, and expiry date
2. Record monthly sales for each medicine
3. Once at least 2 months of sales data exist, the system trains a Linear Regression model on that data to predict the next month's demand
4. The expiry engine checks each medicine's expiry date against today's date and categorizes it automatically
5. The GUI dashboard summarizes total medicines, expired count, expiring-soon count, and total stock in real time

## Running the Project

### Terminal version
python3 app.py

### GUI version
python3 gui_app.py

### Requirements
pip install pandas scikit-learn matplotlib

## Future Improvements

- Web-based dashboard using Flask
- Multi-user authentication
- Export reports to PDF/Excel
- More advanced forecasting models (e.g., ARIMA, Prophet)

## Author

Bellamkonda Janardhan