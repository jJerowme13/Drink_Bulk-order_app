import streamlit as st
import json
import os

# 定義資料儲存檔案
FILE = 'orders.json'


def load_orders():
    """從 JSON 讀取訂單記錄"""
    if not os.path.exists(FILE):
        return []
    with open(FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_orders(orders):
    """將訂單記錄存入 JSON 檔案"""
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


st.set_page_config(page_title="班級飲料團購統計", page_icon="🧋")
st.title('🧋 班級飲料團購統計 App')

# 載入現有訂單
orders = load_orders()

# 建立分頁
tab1, tab2 = st.tabs(['📝 登記訂購', '📋 訂單明細與統計'])

# ---- 分頁 1：登記訂單 ----
with tab1:
    with st.form('order_form', clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input('訂購人姓名', placeholder='例如：小明')
            drink = st.text_input('飲料品項', placeholder='例如：珍珠奶茶')
        with col2:
            sugar = st.selectbox('甜度', ['正常糖', '少糖 (7分)', '半糖 (5分)', '微糖 (3分)', '無糖'])
            ice = st.selectbox('冰塊', ['正常冰', '少冰', '微冰', '去冰', '溫熱'])

        amount = st.number_input('金額 (元)', min_value=0, step=5, value=50)
        submitted = st.form_submit_button('送出訂單')

    if submitted:
        if name.strip() == '' or drink.strip() == '':
            st.error('姓名與飲料品項皆不能為空白！')
        elif amount <= 0:
            st.error('金額必須大於 0 元！')
        else:
            orders.append({
                '姓名': name.strip(),
                '飲料': drink.strip(),
                '甜度': sugar,
                '冰塊': ice,
                '金額': int(amount)
            })
            save_orders(orders)
            st.success(f'已為【{name}】登記：{drink} ({sugar}/{ice}) - {amount} 元！')

# ---- 分頁 2：明細與統計 ----
with tab2:
    total_cups = len(orders)
    total_amount = sum(item['金額'] for item in orders)

    # 顯示總杯數與總金額指標
    m1, m2 = st.columns(2)
    m1.metric('總杯數', f'{total_cups} 杯')
    m2.metric('總金額', f'{total_amount} 元')

    st.divider()
    st.subheader('訂單明細清單')
    if orders:
        st.dataframe(orders, use_container_width=True)

        # 刪除單筆訂單功能
        st.subheader('管理訂單')
        labels = [f"{idx + 1}. {r['姓名']} - {r['飲料']} (${r['金額']})" for idx, r in enumerate(orders)]
        delete_idx = st.selectbox('選擇要取消的訂單', range(len(orders)), format_func=lambda i: labels[i])

        if st.button('取消這筆訂單'):
            removed = orders.pop(delete_idx)
            save_orders(orders)
            st.success(f"已刪除【{removed['姓名']}】的訂單！")
            st.rerun()

        # 下載備份按鈕
        st.download_button(
            '下載訂單備份 (orders.json)',
            json.dumps(orders, ensure_ascii=False, indent=2),
            file_name='orders.json'
        )
    else:
        st.info('目前尚無任何訂單記錄，請先至「登記訂購」分頁新增。')
