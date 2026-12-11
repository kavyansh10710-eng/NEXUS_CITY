import streamlit as st


def apply_theme():
    """
    NEXUS CITY AI — Premium dark-glass theme.
    Designed to work with the root-level background.png image loaded by app.py.
    Keeps the background visible while placing readable, blurred glass surfaces
    behind dashboard content.
    """

    st.markdown(
        """
        <style>
        :root {
            --nexus-text: #F4F8FF;
            --nexus-muted: #B8C7DC;
            --nexus-cyan: #42D9FF;
            --nexus-blue: #438BFF;
            --nexus-purple: #A78BFA;
            --nexus-border: rgba(130, 190, 255, 0.22);
            --nexus-glass: rgba(7, 17, 35, 0.78);
            --nexus-glass-strong: rgba(5, 14, 30, 0.90);
        }

        /* Main app: do not replace background.png set by app.py */
       .stApp {
            color: var(--nexus-text);
            background: transparent !important;
        }


        [data-testid="stAppViewContainer"] {
            background: transparent !important;
        }

        .main {
            background: transparent !important;
        }
        [data-testid="stHeader"] {
            background: rgba(5, 14, 30, 0.45) !important;
        }

        [data-testid="stToolbar"] {
            right: 1rem;
        }

        /* Text clarity */
        html, body, [class*="css"], .stMarkdown, p, li, label {
            color: var(--nexus-text);
        }

        h1, h2, h3, h4 {
            color: #F7FBFF !important;
            letter-spacing: -0.02em;
        }

        p, li, .stCaption, small {
            color: var(--nexus-muted);
        }

        a {
            color: var(--nexus-cyan) !important;
            text-decoration: none;
        }

        a:hover {
            color: #FFFFFF !important;
            text-decoration: underline;
        }

        /* Sidebar glass panel */
        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                rgba(5, 16, 34, 0.96),
                rgba(8, 25, 49, 0.93)
            ) !important;
            border-right: 1px solid rgba(75, 174, 255, 0.22);
        }

        section[data-testid="stSidebar"] > div {
            background: transparent !important;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #F4F9FF !important;
        }

        /* Main content surfaces: translucent so the city background remains visible */
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stMetric"],
        div[data-testid="stExpander"],
        div[data-testid="stForm"] {
            background: rgba(7, 20, 40, 0.72) !important;
            border: 1px solid var(--nexus-border) !important;
            border-radius: 16px !important;
            backdrop-filter: blur(13px);
            -webkit-backdrop-filter: blur(13px);
        }

        [data-testid="stMetric"] {
            padding: 15px 17px !important;
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.18);
        }

        [data-testid="stMetricLabel"] {
            color: #BBD0E8 !important;
        }

        [data-testid="stMetricValue"] {
            color: #F7FBFF !important;
            font-weight: 750 !important;
        }

        [data-testid="stMetricDelta"] {
            color: #76E6C2 !important;
        }

        /* Inputs */
        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea,
        .stDateInput input,
        .stTimeInput input,
        .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div {
            color: #F4F8FF !important;
            background: rgba(5, 15, 31, 0.88) !important;
            border: 1px solid rgba(112, 177, 245, 0.35) !important;
            border-radius: 10px !important;
        }

        input::placeholder,
        textarea::placeholder {
            color: #91A8C4 !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background: #0B1B33 !important;
            border: 1px solid var(--nexus-border) !important;
        }

        [role="option"] {
            color: #F4F8FF !important;
        }

        /* Buttons */
        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
            color: #FFFFFF !important;
            background: linear-gradient(105deg, #176FD2 0%, #087FAD 55%, #087E83 100%) !important;
            border: 1px solid rgba(116, 218, 255, 0.42) !important;
            border-radius: 11px !important;
            font-weight: 650 !important;
            min-height: 42px;
            box-shadow: 0 6px 20px rgba(0, 125, 210, 0.20);
            transition: all 0.18s ease-in-out;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            border-color: #8DEBFF !important;
            filter: brightness(1.12);
            transform: translateY(-1px);
        }

        .stButton > button:focus,
        .stDownloadButton > button:focus {
            box-shadow: 0 0 0 2px rgba(66, 217, 255, 0.28) !important;
        }

        /* Tabs and radio controls */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(5, 15, 31, 0.55);
            padding: 6px;
            border: 1px solid var(--nexus-border);
            border-radius: 12px;
        }

        .stTabs [data-baseweb="tab"] {
            color: #BBD0E8 !important;
            border-radius: 8px;
        }

        .stTabs [aria-selected="true"] {
            color: #FFFFFF !important;
            background: rgba(32, 113, 203, 0.45) !important;
        }

        /* Alerts and status messages */
        [data-testid="stAlert"] {
            background: rgba(7, 22, 43, 0.88) !important;
            border: 1px solid rgba(100, 177, 245, 0.30) !important;
            border-radius: 13px !important;
            color: #F4F8FF !important;
            backdrop-filter: blur(10px);
        }

        [data-testid="stNotification"] {
            border-radius: 12px !important;
        }

        /* Dataframes */
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            background: rgba(5, 15, 31, 0.82) !important;
            border: 1px solid var(--nexus-border);
            border-radius: 12px;
            overflow: hidden;
        }

        /* Plotly chart backgrounds stay transparent */
        .js-plotly-plot,
        .plot-container,
        .svg-container {
            background: transparent !important;
        }

        /* Dividers */
        hr {
            border-color: rgba(118, 183, 245, 0.22) !important;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-track {
            background: rgba(4, 13, 27, 0.55);
        }

        ::-webkit-scrollbar-thumb {
            background: rgba(72, 143, 218, 0.55);
            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: rgba(66, 217, 255, 0.72);
        }

        /* Mobile readability */
        @media (max-width: 768px) {
            h1 { font-size: 1.8rem !important; }
            h2 { font-size: 1.45rem !important; }
            [data-testid="stMetric"] { padding: 11px !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    
