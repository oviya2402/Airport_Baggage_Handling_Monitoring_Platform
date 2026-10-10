import streamlit as st
import pandas as pd
import requests

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AeroTrack | Baggage Monitoring",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"

# =========================================================
# AIRPORT-THEMED DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 85% 5%,
            rgba(30, 100, 180, 0.18),
            transparent 35%
        ),
        linear-gradient(135deg, #071426 0%, #0B1D33 55%, #102943 100%);
    color: #F1F5F9;
}

header[data-testid="stHeader"] {
    background: transparent;
}

section[data-testid="stSidebar"] {
    background: #09182A;
    border-right: 1px solid #203954;
}

section[data-testid="stSidebar"] * {
    color: #EAF2FC;
}

h1, h2, h3 {
    color: #F8FAFC !important;
}

p, label, span {
    color: #D8E4F2;
}

.hero {
    background: linear-gradient(120deg, #102E4E, #164D76);
    border: 1px solid #32678F;
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 24px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.18);
}

.hero-title {
    font-size: 34px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 15px;
    color: #D2E6F8;
}

.section-card {
    background: rgba(19, 43, 68, 0.90);
    border: 1px solid #294966;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 18px;
}

.metric-card {
    background: linear-gradient(145deg, #122C48, #173B5D);
    border: 1px solid #315675;
    border-radius: 16px;
    padding: 20px;
    min-height: 120px;
}

.metric-label {
    color: #BBD1E5;
    font-size: 14px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 800;
    margin-top: 8px;
}

.login-box {
    background: rgba(12, 30, 50, 0.96);
    border: 1px solid #315675;
    border-radius: 22px;
    padding: 28px;
    box-shadow: 0 15px 45px rgba(0,0,0,0.25);
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 0.4px;
}

.brand-accent {
    color: #55B8FF;
}

.small-muted {
    color: #AFC4D9;
    font-size: 13px;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #1687E8, #36B3F5);
    color: white;
    font-weight: 700;
    border: none;
    border-radius: 10px;
    min-height: 43px;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #0872CD, #2199DF);
    color: white;
    border: none;
}

input, textarea {
    border-radius: 8px !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #294966;
    border-radius: 12px;
    overflow: hidden;
}

hr {
    border-color: #29435D;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "logged_in": False,
    "token": "",
    "username": "",
    "role": "",
    "page": "Dashboard"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# API HELPERS
# =========================================================

def api_headers():
    return {
        "Authorization": f"Bearer {st.session_state.token}",
        "Content-Type": "application/json"
    }


def show_api_error(error):
    if isinstance(error, requests.exceptions.ConnectionError):
        st.error(
            "Cannot connect to FastAPI. "
            "Please make sure your backend terminal is running."
        )
    elif isinstance(error, requests.exceptions.Timeout):
        st.error("The backend took too long to respond.")
    elif isinstance(error, requests.exceptions.HTTPError):
        st.error(f"Backend request failed: {error}")
    elif isinstance(error, requests.exceptions.RequestException):
        st.error(f"Request failed: {error}")
    else:
        st.error(f"Unexpected error: {error}")


def get_payload(response):
    """
    Support both direct JSON responses and responses wrapped
    in {success, data, message}.
    """
    try:
        result = response.json()
    except ValueError:
        return None

    if isinstance(result, dict) and "data" in result:
        return result["data"]

    return result


def fetch_baggage():
    response = requests.get(
        f"{API_URL}/api/baggage",
        headers=api_headers(),
        timeout=10
    )

    response.raise_for_status()
    data = get_payload(response)

    if data is None:
        return []

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        if isinstance(data.get("items"), list):
            return data["items"]

        if isinstance(data.get("baggage"), list):
            return data["baggage"]

    return []


def baggage_value(bag, *keys, default=None):
    """Read a value even if the API uses different key casing."""
    if not isinstance(bag, dict):
        return default

    for key in keys:
        if key in bag:
            return bag[key]

    lowered = {str(k).lower(): v for k, v in bag.items()}

    for key in keys:
        if key.lower() in lowered:
            return lowered[key.lower()]

    return default


def baggage_tag(bag):
    return baggage_value(
        bag,
        "baggage_tag",
        "Baggage ID",
        "tag",
        default=""
    )


def baggage_status(bag):
    return baggage_value(
        bag,
        "current_status",
        "Status",
        "status",
        default="Unknown"
    )


def baggage_db_id(bag):
    return baggage_value(
        bag,
        "id",
        "baggage_id",
        default=None
    )


def show_success_response(response, fallback_message):
    try:
        result = response.json()
    except ValueError:
        result = None

    if response.ok:
        if isinstance(result, dict) and result.get("success") is False:
            st.error(result.get("message", "The operation failed."))
        else:
            message = fallback_message

            if isinstance(result, dict) and result.get("message"):
                message = result["message"]

            st.success(message)
    else:
        message = f"Request failed with HTTP {response.status_code}."

        if isinstance(result, dict):
            message = result.get("detail") or result.get(
                "message",
                message
            )

        st.error(message)


# =========================================================
# LOGIN PAGE
# =========================================================

def login_page():

    left, right = st.columns([1.15, 0.85], gap="large")

    with left:
        st.markdown("""
        <div style="padding:45px 10px 20px 5px;">
            <div style="font-size:65px;">✈️ 🧳</div>

            <div class="brand">
                AERO<span class="brand-accent">TRACK</span>
            </div>

            <div style="
                font-size:39px;
                font-weight:800;
                color:white;
                line-height:1.2;
                margin-top:22px;">
                Smarter Baggage.<br>
                Smoother Journeys.
            </div>

            <p style="
                font-size:16px;
                color:#C3D8EB;
                margin-top:18px;
                max-width:490px;">
                Airport Baggage Handling and Monitoring Platform
            </p>

            <div style="
                margin-top:35px;
                padding:20px;
                background:rgba(20,65,100,0.45);
                border:1px solid #315675;
                border-radius:16px;">

                <div style="font-size:15px;color:#FFFFFF;">
                    🛫 &nbsp; Baggage registration
                </div>

                <div style="font-size:15px;color:#FFFFFF;margin-top:13px;">
                    📍 &nbsp; Real-time status visibility
                </div>

                <div style="font-size:15px;color:#FFFFFF;margin-top:13px;">
                    🔐 &nbsp; Secure user authentication
                </div>
            </div>

            <p class="small-muted" style="margin-top:24px;">
                AIRPORT OPERATIONS • BAGGAGE VISIBILITY • MONITORING
            </p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("<br><br>", unsafe_allow_html=True)

        st.markdown("""
        <div class="login-box">
            <div style="font-size:36px;">🔐</div>
            <div style="font-size:27px;font-weight:800;color:white;">
                Welcome Back
            </div>
            <div class="small-muted">
                Sign in to access the baggage monitoring system.
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign In  →",
                use_container_width=True
            )

        if submitted:
            if not username.strip() or not password:
                st.warning("Please enter your username and password.")

            else:
                try:
                    response = requests.post(
                        f"{API_URL}/api/auth/login",
                        json={
                            "username": username.strip(),
                            "password": password
                        },
                        timeout=10
                    )

                    try:
                        result = response.json()
                    except ValueError:
                        result = {}

                    if (
                        response.ok
                        and isinstance(result, dict)
                        and result.get("success") is True
                    ):
                        data = result.get("data") or {}
                        token = data.get("token")

                        if token:
                            st.session_state.logged_in = True
                            st.session_state.token = token
                            st.session_state.username = data.get(
                                "username",
                                username.strip()
                            )
                            st.session_state.role = data.get(
                                "role",
                                "user"
                            )

                            st.session_state.page = "Dashboard"

                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error(
                                "The backend response did not contain "
                                "a JWT token."
                            )

                    else:
                        st.error(
                            result.get(
                                "message",
                                result.get(
                                    "detail",
                                    "Invalid username or password."
                                )
                            )
                        )

                except requests.exceptions.RequestException as error:
                    show_api_error(error)

        st.markdown("""
        <p class="small-muted" style="text-align:center;margin-top:20px;">
            Secure access • Airport Baggage Monitoring
        </p>
        """, unsafe_allow_html=True)


# =========================================================
# DASHBOARD
# =========================================================

def dashboard_page():

    st.markdown("""
    <div class="hero">
        <div class="hero-title">✈️ Baggage Operations Dashboard</div>
        <div class="hero-subtitle">
            Monitor baggage records and status across airport operations.
        </div>
    </div>
    """, unsafe_allow_html=True)

    try:
        bags = fetch_baggage()

        total = len(bags)

        checked_in = sum(
            1 for bag in bags
            if str(baggage_status(bag)).lower() == "checked-in"
        )

        in_transit = sum(
            1 for bag in bags
            if str(baggage_status(bag)).lower() == "in transit"
        )

        delayed = sum(
            1 for bag in bags
            if str(baggage_status(bag)).lower() == "delayed"
        )

        missing = sum(
            1 for bag in bags
            if str(baggage_status(bag)).lower() == "missing"
        )

        c1, c2, c3, c4 = st.columns(4)

        metrics = [
            (c1, "🧳 Total Baggage", total),
            (c2, "✅ Checked-In", checked_in),
            (c3, "🛫 In Transit", in_transit),
            (c4, "⚠️ Delayed / Missing", delayed + missing)
        ]

        for col, label, value in metrics:
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        st.subheader("Recent Baggage Records")

        if bags:
            rows = []

            for bag in bags:
                rows.append({
                    "Baggage Tag": baggage_tag(bag),
                    "Passenger ID": baggage_value(
                        bag, "passenger_id", default="-"
                    ),
                    "Flight ID": baggage_value(
                        bag, "flight_id", default="-"
                    ),
                    "Weight (kg)": baggage_value(
                        bag, "weight", "Weight", default="-"
                    ),
                    "Current Status": baggage_status(bag)
                })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No baggage records were returned by the backend.")

    except requests.exceptions.RequestException as error:
        show_api_error(error)


# =========================================================
# REGISTER BAGGAGE
# =========================================================

def register_page():

    st.title("🧳 Register Baggage")
    st.write("Register a baggage item against a passenger and flight.")

    with st.form("register_baggage_form"):

        col1, col2 = st.columns(2)

        with col1:
            tag = st.text_input(
                "Baggage Tag",
                placeholder="Example: BG004"
            )

            passenger_id = st.number_input(
                "Passenger ID",
                min_value=1,
                value=1,
                step=1
            )

            weight = st.number_input(
                "Weight (kg)",
                min_value=0.1,
                max_value=100.0,
                value=15.0,
                step=0.5
            )

        with col2:
            flight_id = st.number_input(
                "Flight ID",
                min_value=1,
                value=1,
                step=1
            )

            status = st.selectbox(
                "Initial Status",
                [
                    "Checked-In",
                    "Security Check",
                    "Loading"
                ]
            )

        submitted = st.form_submit_button(
            "Register Baggage",
            use_container_width=True
        )

    if submitted:

        if not tag.strip():
            st.warning("Please enter a baggage tag.")

        else:
            payload = {
                "baggage_tag": tag.strip(),
                "passenger_id": int(passenger_id),
                "flight_id": int(flight_id),
                "weight": float(weight),
                "current_status": status
            }

            try:
                response = requests.post(
                    f"{API_URL}/api/baggage",
                    json=payload,
                    headers=api_headers(),
                    timeout=10
                )

                show_success_response(
                    response,
                    f"Baggage {tag} registration request completed."
                )

            except requests.exceptions.RequestException as error:
                show_api_error(error)


# =========================================================
# TRACK BAGGAGE
# =========================================================

def track_page():

    st.title("🔍 Track Baggage")
    st.write("Search for a baggage tag in the backend database.")

    tag = st.text_input(
        "Baggage Tag",
        placeholder="Example: BG001"
    )

    if st.button("Search Baggage"):

        if not tag.strip():
            st.warning("Enter a baggage tag first.")
            return

        try:
            bags = fetch_baggage()

            found = next(
                (
                    bag for bag in bags
                    if str(baggage_tag(bag)).lower()
                    == tag.strip().lower()
                ),
                None
            )

            if found:
                st.success("Baggage record found.")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Baggage Tag",
                    str(baggage_tag(found))
                )

                col2.metric(
                    "Weight (kg)",
                    str(
                        baggage_value(
                            found, "weight", "Weight", default="-"
                        )
                    )
                )

                col3.metric(
                    "Current Status",
                    str(baggage_status(found))
                )

                st.write("**Complete record**")
                st.json(found)

            else:
                st.warning(
                    "No matching baggage tag was found in the backend."
                )

        except requests.exceptions.RequestException as error:
            show_api_error(error)


# =========================================================
# UPDATE STATUS
# =========================================================

def update_status_page():

    st.title("🔄 Update Baggage Status")

    st.write(
        "Choose a baggage record and update its current status."
    )

    try:
        bags = fetch_baggage()

    except requests.exceptions.RequestException as error:
        show_api_error(error)
        return

    if not bags:
        st.info("No baggage records are available.")
        return

    options = {}

    for bag in bags:
        tag = baggage_tag(bag)
        db_id = baggage_db_id(bag)

        if tag and db_id is not None:
            options[f"{tag} — {baggage_status(bag)}"] = bag

    if not options:
        st.warning(
            "The baggage API did not return baggage database IDs. "
            "Please check its response format."
        )
        return

    selected_label = st.selectbox(
        "Select Baggage",
        list(options.keys())
    )

    selected_bag = options[selected_label]