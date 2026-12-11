import streamlit as st

def apply_theme():

    st.markdown("""
    <style>

    /* Main App */

    .stApp{
        background: transparent !important;
        color: white !important;
    }

    [data-testid="stAppViewContainer"]{
        background: transparent !important;
    }

    /* Sidebar */

    [data-testid="stSidebar"]{
        background: rgba(5,15,30,0.90) !important;
        border-right: 1px solid rgba(0,229,255,0.20);
    }

    /* Titles */

    h1{
        color:white !important;
        font-weight:700 !important;
    }

    h2,h3,h4{
        color:#D4AF37 !important;
    }

    /* Metrics */

    div[data-testid="metric-container"]{

        background: rgba(10,20,40,0.75);

        border:1px solid rgba(0,229,255,0.25);

        border-radius:15px;

        backdrop-filter: blur(15px);

        box-shadow:
        0 0 15px rgba(0,229,255,0.20);
    }

    /* Select Box */

    .stSelectbox > div > div{

        background: rgba(20,20,20,0.85) !important;

        border:1px solid rgba(255,215,0,0.15);

        border-radius:12px;

        color:white !important;
    }

    /* Input */

    .stTextInput input,
    .stTextArea textarea{

        background: rgba(10,20,40,0.8) !important;

        color:white !important;

        border:1px solid rgba(0,229,255,.2);
    }

    /* Button */

    .stButton button{

        background:
        linear-gradient(
        90deg,
        #0B84FF,
        #00C8FF
        ) !important;

        color:white !important;

        border:none !important;

        border-radius:14px !important;

        font-weight:600 !important;

        box-shadow:
        0 0 20px rgba(0,229,255,0.35);
    }

    .stButton button:hover{

        transform:translateY(-2px);

        box-shadow:
        0 0 25px rgba(0,229,255,0.55);
    }

    /* Cards */

    .ai-card{

        background:
        rgba(10,20,40,0.75);

        border:1px solid rgba(
        0,229,255,0.25);

        border-radius:20px;

        padding:20px;

        backdrop-filter:blur(15px);

        color:white;
    }

    /* Alerts */

    .stAlert{

        background:
        rgba(10,20,40,0.85)
        !important;

        border:1px solid
        rgba(0,229,255,.25)
        !important;
    }

    /* Dataframe */

    [data-testid="stDataFrame"]{

        background:
        rgba(10,20,40,0.80);

        border-radius:15px;
    }

    </style>
    """, unsafe_allow_html=True)
