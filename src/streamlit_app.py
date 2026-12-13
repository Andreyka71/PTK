import streamlit as st
import requests
import pandas as pd
from src.config import API_URL

st.set_page_config(page_title="ОКПП АО СЛПК", layout="wide")
st.title("Формирование объёмно-календарного плана")

try:
    workshops = requests.get(f"{API_URL}/workshops").json()
    products = requests.get(f"{API_URL}/products").json()
except Exception as e:
    st.error(f"Ошибка подключения к API. Запущен ли бэкенд? Детали: {e}")
    st.stop()

tab1, tab2 = st.tabs(["Текущие планы", "Создать план"])

with tab1:
    plans = requests.get(f"{API_URL}/plans").json()
    if plans:
        df = pd.DataFrame(plans)
        df['Цех'] = df['workshop_id'].apply(lambda x: next((w['name'] for w in workshops if w['id'] == x), x))
        df['Продукт'] = df['product_id'].apply(lambda x: next((p['name'] for p in products if p['id'] == x), x))
        st.dataframe(df[['id', 'Цех', 'Продукт', 'period_start', 'period_end', 'planned_volume_tons', 'status']], use_container_width=True)
    else:
        st.info("Планов пока нет.")

with tab2:
    with st.form("create_plan_form"):
        selected_workshop = st.selectbox("Цех", options=[w['id'] for w in workshops], format_func=lambda x: next(w['name'] for w in workshops if w['id'] == x))
        selected_product = st.selectbox("Продукция", options=[p['id'] for p in products], format_func=lambda x: next(p['name'] for p in products if p['id'] == x))
        volume = st.number_input("Объем (тонн)", min_value=1.0, value=100.0)
        
        col1, col2 = st.columns(2)
        start_date = col1.date_input("Начало периода")
        end_date = col2.date_input("Конец периода")
        
        submitted = st.form_submit_button("Отправить запрос в API")
        
        if submitted:
            payload = {
                "plans": [{
                    "period_start": str(start_date),
                    "period_end": str(end_date),
                    "workshop_id": selected_workshop,
                    "product_id": selected_product,
                    "planned_volume_tons": volume
                }]
            }
            response = requests.post(f"{API_URL}/plans/batch", json=payload)
            
            if response.status_code == 201:
                st.success("План успешно создан!")
                st.rerun()
            else:
                error_msg = response.json().get("detail", "Неизвестная ошибка")
                st.error(f"Ошибка: {error_msg}")