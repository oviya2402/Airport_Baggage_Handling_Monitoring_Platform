import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="AeroTrack",
    page_icon="✈️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071426, #123b70);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #102747;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "baggage" not in st.session_state:
    st.session_state.baggage = {
        "BG001": {
            "flight": "AI202",
            "passenger": "Oviya Passenger",
            "weight": 18.5,
            "status": "Checked-In",
            "history": [
                ("Checked-In", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
            ]
        },
        "BG002": {
            "flight": "AI202",
            "passenger": "Passenger One",
            "weight": 20.5,
            "status": "In Transit",
            "history": [
                ("Checked-In", datetime.now().strftime("%d-%m-%Y %H:%M:%S")),
                ("In Transit", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
            ]
        }
    }

st.title("✈️ AeroTrack")
st.caption("Airport Baggage Handling and Monitoring Platform")

if not st.session_state.logged_in:
    st.subheader("🔐 Login")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

    if submit:
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid username or password.")

else:
    baggage = st.session_state.baggage

    st.sidebar.title("AeroTrack Menu")
    page = st.sidebar.radio(
        "Choose a page",
        ["Dashboard", "Register Baggage", "Track Baggage",
         "Update Status", "Status History"]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    if page == "Dashboard":
        st.header("📊 Baggage Dashboard")
        total = len(baggage)
        transit = sum(1 for b in baggage.values()
                      if b["status"] == "In Transit")
        delayed = sum(1 for b in baggage.values()
                      if b["status"] == "Delayed")

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Baggage", total)
        c2.metric("In Transit", transit)
        c3.metric("Delayed", delayed)

        st.subheader("Recent Baggage")
        rows = []
        for tag, b in baggage.items():
            rows.append({
                "Tag ID": tag,
                "Flight": b["flight"],
                "Passenger": b["passenger"],
                "Weight (kg)": b["weight"],
                "Current Status": b["status"]
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)

    elif page == "Register Baggage":
        st.header("📦 Register New Baggage")
        with st.form("register"):
            tag = st.text_input("Unique Baggage Tag ID").strip().upper()
            passenger = st.text_input("Passenger Name")
            flight = st.text_input("Flight Number")
            weight = st.number_input("Weight (kg)", min_value=0.1, value=10.0)
            submit = st.form_submit_button("Register Baggage")

        if submit:
            if not tag or not passenger.strip() or not flight.strip():
                st.error("Please fill in all fields.")
            elif tag in baggage:
                st.error("This baggage tag already exists.")
            else:
                now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                baggage[tag] = {
                    "flight": flight.strip().upper(),
                    "passenger": passenger.strip(),
                    "weight": weight,
                    "status": "Checked-In",
                    "history": [("Checked-In", now)]
                }
                st.success(f"Baggage {tag} registered successfully!")

    elif page == "Track Baggage":
        st.header("🔎 Track Baggage")
        tag = st.text_input("Enter baggage tag ID").strip().upper()

        if st.button("Track Now"):
            if tag in baggage:
                b = baggage[tag]
                st.success("Baggage found!")
                c1, c2 = st.columns(2)
                c1.metric("Current Status", b["status"])
                c2.metric("Weight", f'{b["weight"]} kg')
                st.write("**Baggage Tag:**", tag)
                st.write("**Flight Number:**", b["flight"])
                st.write("**Passenger:**", b["passenger"])
                st.subheader("Tracking Timeline")
                for status, time in b["history"]:
                    st.write(f"📍 **{status}** — {time}")
            else:
                st.error("Baggage tag not found. Check the ID or register it first.")

    elif page == "Update Status":
        st.header("🔄 Update Baggage Status")
        tag = st.selectbox("Select Baggage Tag", list(baggage.keys()))
        statuses = [
            "Checked-In", "Security Check", "Loading",
            "In Transit", "Arrived", "Claimed", "Delayed", "Missing"
        ]
        st.write("Current status:", baggage[tag]["status"])
        new_status = st.selectbox("New Status", statuses)

        if st.button("Update Status"):
            if new_status == baggage[tag]["status"]:
                st.info("Baggage already has this status.")
            else:
                now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                baggage[tag]["status"] = new_status
                baggage[tag]["history"].append((new_status, now))
                st.success(f"{tag} status updated to {new_status}!")

    elif page == "Status History":
        st.header("🕒 Baggage Status History")
        tag = st.selectbox("Select Baggage Tag", list(baggage.keys()))
        st.write("**Baggage:**", tag)
        for status, time in baggage[tag]["history"]:
            st.write(f"📍 {time} — **{status}**")