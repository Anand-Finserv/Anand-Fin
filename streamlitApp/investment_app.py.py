import streamlit as st
import pandas as pd
import time
import random
from datetime import datetime
import yfinance as yf 

# -----------------------------------------------------------------------------
# HELPER FUNCTIONS (yfinance integrated with CSV)
# -----------------------------------------------------------------------------

# CSV फ़ाइल को एक बार लोड करने के लिए (Resource Caching)
@st.cache_resource
def load_stock_map():
    try:
        # सुनिश्चित करें कि stocks_mapping.csv फ़ाइल उसी फ़ोल्डर में है
        df = pd.read_csv("stocks_mapping.csv")
        # DataFrame को {Ticker_Symbol} डिक्शनरी में बदलें
        return dict (zip(df['Ticker_Symbol']))
    except FileNotFoundError:
        st.error("Error: stocks_mapping.csv not found. Please create the file.")
        # यदि CSV नहीं मिलती है, तो कम से कम कुछ डिफ़ॉल्ट एंट्री लौटाएँ
        return {
             "TATAMOTORS.", 
             "RELIANCE"
        }

# ग्लोबल स्टॉक मैपिंग डिक्शनरी
STOCK_TICKER_MAP = load_stock_map()

# लाइव CMP प्राप्त करने के लिए (अब CSV से पढ़कर)
def get_ticker_symbol(stock_name):
    return STOCK_TICKER_MAP.get(stock_name.upper().strip(), None)

@st.cache_data(ttl=60) # 60 सेकंड के लिए डेटा को कैश करें
def get_live_cmp(stock_name):
    ticker = get_ticker_symbol(stock_name)
    if ticker:
        try:
            stock_data = yf.Ticker(ticker).history(period='1d')
            if not stock_data.empty:
                return round(stock_data['Close'].iloc[-1], 2)
            return None
        except Exception as e:
            # st.error(f"Error fetching {stock_name}: {e}")
            return None 
    return None

# ... (बाकी फ़ंक्शन जैसे calculate_pnl, client_dashboard, आदि)
# -----------------------------------------------------------------------------
# CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Anand Finserv",
    page_icon="📈",
    layout="centered",
    initial_sidebar_state="expanded" 
)

# -----------------------------------------------------------------------------
# CSS STYLING (THE FIX FOR COLORS & SIDEBAR)
# -----------------------------------------------------------------------------
st.markdown("""
    <style>
    /* 1. FORCE LIGHT BACKGROUND (Overrides Dark Mode) */
    [data-testid="stAppViewContainer"] {
        background-color: #f5f7f9; /* Light Gray Background */
    }
    [data-testid="stHeader"] {
        background-color: rgba(0,0,0,0); /* Transparent Header */
    }
    [data-testid="stSidebar"] {
        background-color: #ffffff; /* White Sidebar */
        border-right: 1px solid #e0e0e0;
    }
    
    /* 2. FORCE BLACK TEXT EVERYWHERE */
    h1, h2, h3, h4, h5, h6, p, span, div, label {
        color: #000000 !important;
    }
    
    /* 3. CARD STYLING */
    .stock-card { 
        background-color: white; 
        padding: 20px; 
        border-radius: 12px; 
        box-shadow: 0 2px 8px rgba(0,0,0,0.08); /* Fixed box_shadow typo */
        margin-bottom: 15px; 
        border-left: 5px solid #00c853; 
        display: flex;
        align-items: center;
    }
    .stock-card img {
        border-radius: 50%;
        margin-right: 15px;
        object-fit: contain;
    }

    .locked-card { 
        background-color: #e8eaed; 
        padding: 20px; 
        border-radius: 12px; 
        margin-bottom: 15px; 
        border-left: 5px solid #757575; 
        text-align: center; 
    }
    
    /* 4. SIDEBAR USER PROFILE BOX */
    .user-box {
        background-color: #e3f2fd;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
        border: 1px solid #bbdefb;
        text-align: center;
    }
    
    /* 5. BUTTON STYLING */
    .stButton>button { 
        width: 100%; 
        border-radius: 8px; 
        font-weight: 600; 
        border: 1px solid #ccc;
    }
    
    /* Status Tag */
    .status-tag {
        font-size: 0.7em; 
        background: #e8f5e9; 
        color: #2e7d32 !important; 
        padding: 4px 8px; 
        border-radius: 4px; 
        font-weight: bold;
        margin-left: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# --- SHARED DATA STORE ---
@st.cache_resource
def get_shared_db():
    return [
        #{"id": 101, "stock": "TATA MOTORS", "type": "BUY", "entry_price": 980.0, "stop_loss": 960.0, "target": 1050.0, "status": "Active", "date": "2023-10-25"},
        #{"id": 99, "stock": "RELIANCE", "type": "BUY", "entry_price": 2300.0, "exit_price": 2450.0, "stop_loss": 2250.0, "target": 2450.0, "status": "Closed", "date": "2023-10-20"}
    ]

levels_db = get_shared_db()

# --- USER SESSION STATE ---
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'user_type' not in st.session_state: st.session_state.user_type = "Client"
if 'user_phone' not in st.session_state: st.session_state.user_phone = ""
if 'user_name' not in st.session_state: st.session_state.user_name = "Guest"
if 'accepted_levels' not in st.session_state: st.session_state.accepted_levels = []

# -----------------------------------------------------------------------------
# HELPER FUNCTIONS (CMP function removed)
# -----------------------------------------------------------------------------
# CMP function removed: get_live_cmp(stock_name, base_price)

def calculate_pnl(call_type, entry, exit_price): # Renamed current_price to exit_price for clarity in history
    if call_type == "BUY": return round(exit_price - entry, 2)
    else: return round(entry - exit_price, 2)

def get_logo_url(stock_name):
    stock_clean = stock_name.upper().strip()
    domain_map = {
        "RELIANCE": "relianceindustries.com", "TATA MOTORS": "tatamotors.com",
        "TATA STEEL": "tatasteel.com", "TCS": "tcs.com", "INFOSYS": "infosys.com",
        "HDFC BANK": "hdfcbank.com", "ICICI BANK": "icicibank.com", "SBI": "sbi.co.in",
        "WIPRO": "wipro.com", "ITC": "itcportal.com", "MARUTI": "marutisuzuki.com",
        "BAJFINANCE": "bajajfinserv.in", "ASIANPAINTS": "asianpaints.com",
        "ADANI": "adani.com", "ZOMATO": "zomato.com"
    }
    if stock_clean in domain_map:
        return f"https://logo.clearbit.com/{domain_map[stock_clean]}"
    elif "NIFTY" in stock_clean or "SENSEX" in stock_clean:
        return "https://img.icons8.com/color/48/bullish.png"
    else:
        return "https://img.icons8.com/fluency/48/stock-market.png"

def delete_level(level_id):
    """Deletes a level from the shared database."""
    global levels_db
    levels_db[:] = [level for level in levels_db if level["id"] != level_id]


# -----------------------------------------------------------------------------
# VIEWS
# -----------------------------------------------------------------------------

def login_page():
    # ... (Login page remains the same)
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.image("https://img.icons8.com/clouds/200/growth.png", width=120)
    
    st.markdown("<h2 style='text-align: center;'>Anand Finserv</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray !important;'>Secure Client Portal</p>", unsafe_allow_html=True)
    st.write("")

    with st.container():
        login_mode = st.radio("Login As:", ["Client", "Admin"], horizontal=True, label_visibility="collapsed")

        if login_mode == "Client":
            name = st.text_input("Full Name", placeholder="e.g. Rahul Sharma")
            phone = st.text_input("Mobile Number", placeholder="e.g. 9876543210")
            
            if st.button("🚀 Access Dashboard"):
                if len(phone) >= 10 and phone.isdigit() and len(name) > 2:
                    st.session_state.user_phone = phone
                    st.session_state.user_name = name
                    st.session_state.user_type = "Client"
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("Please enter a valid Name and Mobile Number.")

        elif login_mode == "Admin":
            password = st.text_input("Admin Password", type="password")
            if st.button("Admin Login"):
                if password == "admin123":
                    st.session_state.user_type = "Admin"
                    st.session_state.user_name = "Admin"
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("Wrong Password")

def client_dashboard():
    # --- LEFT SIDEBAR (FORCED OPEN) ---
    with st.sidebar:
        st.title("Menu")
        
        # User Profile Box
        st.markdown(f"""
        <div class="user-box">
            <h3 style="margin:0; color: #1565c0 !important;">👤 {st.session_state.user_name.split()[0]}</h3>
            <p style="margin:0; font-size: 0.9em; color: #555 !important;">📞 {st.session_state.user_phone}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.success("🟢 Market: OPEN")
        
        st.markdown("---")
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.rerun()

    # --- MAIN CONTENT ---
    st.title("My Portfolio")
    st.markdown("Recommendations from **Anand Finserv**")
    
    tab1, tab2 = st.tabs(["⚡ Live Levels", "📜 Performance History"])

    with tab1:
        # Refresh button is now removed as there is no live data
        # if st.button("🔄 Refresh Market Data"): st.rerun() 

        active_levels = [l for l in levels_db if l['status'] == "Active"]
        if not active_levels: 
            st.info("No active investment calls right now.")

        for level in active_levels:
            level_id = level['id']
            is_unlocked = level_id in st.session_state.accepted_levels
            logo_url = get_logo_url(level['stock'])
            
            if is_unlocked:
                # CMP, P&L, and Progress Bar logic REMOVED here
                
                # UNLOCKED CARD
                st.markdown(f"""
                <div class="stock-card">
                    <img src="{logo_url}" width="50" height="50">
                    <div style="width: 100%;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h3 style="margin:0;">{level['stock']}</h3>
                            <span class="status-tag">{level['type']}</span>
                        </div>
                        <p style="color: #666 !important; font-size: 0.9em;">**ENTRY:** ₹{level['entry_price']} | **TARGET:** ₹{level['target']} | **SL:** ₹{level['stop_loss']}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Metrics (CMP, P&L) and Progress Bar REMOVED
                st.markdown("---")

            else:
                # LOCKED CARD
                st.markdown(f"""
                <div class="locked-card">
                    <div style="display: flex; align-items: center; justify-content: center; margin-bottom: 10px;">
                        <img src="{logo_url}" width="40" style="opacity: 0.5; filter: grayscale(100%);">
                        <h3 style="margin-left: 10px;">{level['stock']}</h3>
                    </div>
                    <span style="background: #cfd8dc; padding: 4px 8px; border-radius: 4px; font-size: 0.8em; font-weight: bold; color: #333 !important;">{level['type']} CALL</span>
                    <p style="margin-top: 10px; font-size: 0.9em; color: #555 !important;">Premium Opportunity. Accept to view details.</p>
                </div>""", unsafe_allow_html=True)
                
                if st.button(f"Unlock {level['stock']}", key=level_id):
                    st.session_state.accepted_levels.append(level_id)
                    st.rerun()

    with tab2:
        st.subheader("Profit Report")
        closed_levels = [l for l in levels_db if l['status'] == "Closed"]
        
        if closed_levels:
            history_data = []
            total_profit = 0
            for l in closed_levels:
                # Use exit_price for P&L calculation
                gain = calculate_pnl(l['type'], l['entry_price'], l['exit_price']) 
                total_profit += gain
                history_data.append({
                    "Stock": l['stock'], "Type": l['type'], "Entry": l['entry_price'],
                    "Exit": l['exit_price'], "Net P&L": gain
                })
            st.metric("Total Net Profit", f"₹ {total_profit:,.2f}")
            df = pd.DataFrame(history_data)
            st.dataframe(df.style.format({"Entry": "{:.2f}", "Exit": "{:.2f}", "Net P&L": "{:.2f}"})
                .map(lambda x: 'color: green; font-weight: bold' if x > 0 else 'color: red; font-weight: bold', subset=['Net P&L']), use_container_width=True)
        else:
            st.info("No closed trades yet.")

def admin_dashboard():
    st.sidebar.title("Admin Menu")
    st.sidebar.info("🟢 Market: OPEN")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    st.title("💼 Admin Console")
    with st.expander("➕ Add New Recommendation", expanded=True):
        with st.form("add_stock_form"):
            stock_name = st.text_input("Stock Name")
            col1, col2 = st.columns(2)
            call_type = col1.selectbox("Type", ["BUY", "SELL"])
            entry = col2.number_input("Entry", min_value=0.0)
            c3, c4 = st.columns(2)
            target = c3.number_input("Target", min_value=0.0)
            sl = c4.number_input("Stop Loss", min_value=0.0)
            if st.form_submit_button("Publish"):
                if stock_name:
                    levels_db.insert(0, {
                        "id": random.randint(1000, 9999), "stock": stock_name.upper(),
                        "type": call_type, "entry_price": entry, "stop_loss": sl,
                        "target": target, "status": "Active", "date": datetime.now().strftime("%Y-%m-%d")
                    })
                    st.success("Published!")
                    time.sleep(1)
                    st.rerun()

    st.subheader("Active Trades")
    active_levels = [l for l in levels_db if l['status'] == "Active"]
    if active_levels:
        for l in active_levels:
            with st.container():
                c1, c2, c3, c4 = st.columns([2, 1, 1, 1]) # Added one more column for Delete button
                c1.markdown(f"**{l['stock']}** ({l['type']})")
                exit_val = c2.number_input("Exit", key=f"ex_{l['id']}", label_visibility="collapsed")
                if c3.button("Close", key=f"btn_close_{l['id']}"):
                    if exit_val > 0:
                        l['status'] = "Closed"
                        l['exit_price'] = exit_val
                        st.rerun()
                # --- DELETE OPTION ADDED ---
                if c4.button("Delete", key=f"btn_delete_{l['id']}"):
                    delete_level(l['id'])
                    st.warning(f"Deleted {l['stock']}")
                    time.sleep(0.5)
                    st.rerun()
                st.markdown("---") # Add a separator after each level
    else:
        st.info("No active trades.")

if __name__ == "__main__":
    if st.session_state.logged_in:
        if st.session_state.user_type == "Admin": admin_dashboard()
        else: client_dashboard()
    else:
        login_page()    