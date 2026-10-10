import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Airport Baggage Monitoring",
    page_icon=" ",
    layout="wide"
)

# ---------------- LOGIN ----------------

def login_page():

    st.title("Airport Baggage Monitoring Platform")
    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password")


# ---------------- DASHBOARD ----------------

def dashboard():

    st.title("Airport Baggage Handling Monitoring Platform")
    st.write("Welcome to the Airport Baggage Monitoring Dashboard")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    st.divider()

    # Statistics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Baggage", "1,245")

    with col2:
        st.metric("Checked-In", "320")

    with col3:
        st.metric("In Transit", "450")

    with col4:
        st.metric("Delayed", "10")

    st.divider()

    # Baggage Tracking
    st.subheader("Baggage Tracking")

    baggage_id = st.text_input(
        "Enter Baggage ID",
        placeholder="Example: BAG1001"
    )

    if st.button("Track Baggage"):

        if baggage_id:
            st.success(
                f"Baggage {baggage_id} is currently in transit."
            )
        else:
            st.warning("Please enter a Baggage ID.")

    st.divider()

    # Recent Baggage
    st.subheader("Recent Baggage")

    data = {
        "Baggage ID": ["BAG1001", "BAG1002", "BAG1003", "BAG1004"],
        "Flight": ["AI-204", "AI-205", "AI-206", "AI-207"],
        "Destination": ["Delhi", "Mumbai", "Chennai", "Bangalore"],
        "Status": ["Loading", "Sorting", "Arrived", "Delayed"]
    }

    df = pd.DataFrame(data)

    st.dataframe(df, use_container_width=True)


# ---------------- MAIN ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    dashboard()
else:
    login_page()