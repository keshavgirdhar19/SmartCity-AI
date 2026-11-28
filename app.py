import streamlit as st
import sqlite3, uuid, os
from datetime import datetime
from PIL import Image
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="SmartCity AI", page_icon="🏙️", layout="wide")
DB = "smartcity.db"
ISSUES = ["Pothole", "Garbage", "Broken Streetlight", "Waterlogging", "Other"]
STATUSES = ["Pending", "In Progress", "Resolved"]

def db():
    con = sqlite3.connect(DB, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS complaints (
        id TEXT PRIMARY KEY, name TEXT, issue TEXT, description TEXT,
        location TEXT, image_path TEXT, status TEXT, created_at TEXT
    )""")
    con.commit()
    return con

con = db()

def all_reports():
    return pd.read_sql_query("SELECT * FROM complaints ORDER BY created_at DESC", con)

def suggest_issue(filename):
    # Transparent demo classifier: keyword-based fallback, not a trained vision model.
    f = filename.lower()
    rules = {
        "Pothole": ["pothole", "road", "hole"],
        "Garbage": ["garbage", "waste", "trash", "dump"],
        "Broken Streetlight": ["light", "lamp", "streetlight"],
        "Waterlogging": ["water", "flood", "rain", "drain"]
    }
    for label, words in rules.items():
        if any(word in f for word in words):
            return label
    return "Needs human review"

st.sidebar.title("🏙️ SmartCity AI")
page = st.sidebar.radio("Navigate", ["Home", "Report an Issue", "Track Complaint", "Admin Dashboard", "About"])
st.sidebar.caption("Buildathon prototype • Demo data may be used")

if page == "Home":
    st.title("Making Cities Smarter, One Report at a Time.")
    st.subheader("Report civic problems. Track progress. Help build better neighbourhoods.")
    c1,c2,c3 = st.columns(3)
    df = all_reports()
    c1.metric("Reports submitted", len(df))
    c2.metric("Pending", int((df.status=="Pending").sum()) if len(df) else 0)
    c3.metric("Resolved", int((df.status=="Resolved").sum()) if len(df) else 0)
    st.info("This is an independent student prototype, not an official government service. Reports are stored locally in this demo.")
    st.markdown("### How it works")
    a,b,c = st.columns(3)
    a.markdown("**1. Report**\n\nUpload a photo and describe the civic issue.")
    b.markdown("**2. Review**\n\nThe prototype suggests a category and stores the report.")
    c.markdown("**3. Track**\n\nUse your complaint ID to follow its status.")
    st.markdown("### Common civic issues")
    st.write("🕳️ Potholes  •  🗑️ Garbage  •  💡 Streetlights  •  🌧️ Waterlogging")

elif page == "Report an Issue":
    st.title("📝 Report a Civic Issue")
    with st.form("report_form", clear_on_submit=True):
        name = st.text_input("Your name (optional)")
        location = st.text_input("Area / locality", placeholder="e.g. Sector 14, near community park")
        issue = st.selectbox("Issue category", ISSUES)
        description = st.text_area("Describe the problem", placeholder="Tell us what happened and where...")
        photo = st.file_uploader("Upload an issue photo (optional)", type=["png","jpg","jpeg"])
        submitted = st.form_submit_button("Submit Report", type="primary")
    if submitted:
        if not location.strip() or not description.strip():
            st.error("Please enter the area and a short description.")
        else:
            cid = "SC-" + uuid.uuid4().hex[:8].upper()
            image_path = ""
            if photo:
                os.makedirs("uploads", exist_ok=True)
                ext = os.path.splitext(photo.name)[1].lower()
                image_path = os.path.join("uploads", cid + ext)
                with open(image_path, "wb") as f: f.write(photo.getbuffer())
            con.execute("INSERT INTO complaints VALUES (?,?,?,?,?,?,?,?)",
                        (cid, name.strip() or "Anonymous", issue, description.strip(),
                         location.strip(), image_path, "Pending", datetime.now().strftime("%Y-%m-%d %H:%M")))
            con.commit()
            st.success(f"Report submitted! Your Complaint ID is **{cid}**")
            st.warning("Save this ID to track your report.")
            if photo:
                detected = suggest_issue(photo.name)
                st.caption(f"Prototype image-assistance suggestion from filename: {detected}. This is not real visual AI; confirm the category manually.")

elif page == "Track Complaint":
    st.title("🔎 Track Your Complaint")
    cid = st.text_input("Enter your Complaint ID", placeholder="SC-XXXXXXXX").strip().upper()
    if st.button("Track", type="primary") and cid:
        row = con.execute("SELECT * FROM complaints WHERE id=?", (cid,)).fetchone()
        if row:
            st.success("Complaint found")
            x,y = st.columns(2)
            x.metric("Current status", row["status"])
            y.metric("Issue category", row["issue"])
            st.write("**Location:**", row["location"])
            st.write("**Description:**", row["description"])
            st.write("**Submitted:**", row["created_at"])
            if row["image_path"] and os.path.exists(row["image_path"]):
                st.image(row["image_path"], width=350)
        else:
            st.error("No complaint found. Check the ID and try again.")

elif page == "Admin Dashboard":
    st.title("📊 Civic Issue Admin Dashboard")
    st.caption("Demo admin view — no real municipal authority is connected.")
    df = all_reports()
    if df.empty:
        st.info("No reports yet. Submit a test complaint from 'Report an Issue'.")
    else:
        a,b,c = st.columns(3)
        a.metric("Total reports", len(df))
        b.metric("Pending", int((df.status=="Pending").sum()))
        c.metric("Resolved", int((df.status=="Resolved").sum()))
        l,r = st.columns(2)
        with l:
            st.plotly_chart(px.pie(df, names="issue", title="Reports by issue type"), use_container_width=True)
        with r:
            st.plotly_chart(px.bar(df.groupby("status").size().reset_index(name="count"),
                                   x="status", y="count", title="Reports by status"), use_container_width=True)
        st.markdown("### Manage reports")
        for _, row in df.iterrows():
            with st.expander(f'{row["id"]} | {row["issue"]} | {row["location"]} | {row["status"]}'):
                st.write(row["description"])
                new_status = st.selectbox("Update status", STATUSES,
                                          index=STATUSES.index(row["status"]), key=row["id"])
                if st.button("Save status", key="save_"+row["id"]):
                    con.execute("UPDATE complaints SET status=? WHERE id=?", (new_status, row["id"]))
                    con.commit()
                    st.success("Status updated. Refreshing...")
                    st.rerun()
        st.download_button("Download reports CSV", df.to_csv(index=False).encode("utf-8"),
                           "smartcity_reports.csv", "text/csv")

elif page == "About":
    st.title("About SmartCity AI")
    st.write("SmartCity AI is a student-built civic issue reporting and tracking prototype created for the TuteDude Buildathon challenge.")
    st.markdown("""
    **Problem:** Civic problems can be difficult to report and follow up on.

    **Our approach:** A simple citizen reporting interface, complaint IDs, a status workflow, and an analytics dashboard.

    **Current prototype limitations:**
    - Data is stored in a local SQLite database.
    - No government department integration or real-world resolution is claimed.
    - Image assistance is a transparent filename-based demo placeholder, not a trained computer-vision model.
    - Location is entered manually; GPS/maps are not integrated.
    """)
    st.write("Built with Python, Streamlit, SQLite, Pandas and Plotly.")
