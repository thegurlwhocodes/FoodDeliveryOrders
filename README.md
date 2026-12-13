# FoodDeliveryOrders
# 🛵 Food Delivery Data Analysis Dashboard

An analysis of food delivery orders from Karachi, Lahore and Islamabad, with an interactive Streamlit dashboard.

## Links
- **Live app:** https://food-delivery-classproject.streamlit.app/ 
- **Colab notebook:** https://colab.research.google.com/drive/1WH0d1Qtz0_W778RSxsW0OLCnQrnSmczc?usp=sharing

## Features
- Data cleaning: missing values, duplicates, text formatting and outliers
- Key metrics: total orders, average delivery time, revenue and peak time slot
- Sidebar filters: city, time slot and delivery status
- Six charts showing order and delivery trends
- Default dataset, with an option to upload a CSV file
- Download the cleaned data as a CSV file

## Tools Used
Python, NumPy, Pandas, Matplotlib, Seaborn and Streamlit

## Project Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard |
| `food_delivery_orders.csv` | Dataset |
| `requirements.txt` | Required libraries |
| `.streamlit/config.toml` | App theme |

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Key Findings
- Islamabad has the fastest deliveries.
- Dinner is the busiest time slot.
- Higher-value orders generally took longer to deliver.

## Author
Umaima Ansari, AI & Data Science (Basic Level, Batch 16), Saylani IT
