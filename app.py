import sqlite3
from datetime import datetime
import streamlit as st
import pandas as pd

DB = "parking.db"
TOTAL = 10
st.set_page_config(page_title="SmartPark | Parking Management", page_icon="🚗", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:#f3f6fb}
[data-testid="stSidebar"]{background:#12213f}
[data-testid="stSidebar"] *{color:#f2f6ff!important}
.hero{padding:28px;border-radius:18px;color:white;background:linear-gradient(110deg,#14264e,#2866b5);margin-bottom:20px}
.hero h1{color:white;font-size:30px;margin:0}.hero p{color:#dce9ff;margin:7px 0 0}
.metric{background:white;border:1px solid #e4eaf2;border-radius:15px;padding:18px;box-shadow:0 4px 14px #1a30540c}
.ml{font-size:12px;color:#718097;font-weight:700}.mv{font-size:29px;color:#14264e;font-weight:800}
.slot{background:white;border:1px solid #e3eaf2;border-radius:13px;padding:15px;margin-bottom:9px;min-height:105px}
.free{border-left:5px solid #18a66a}.busy{border-left:5px solid #e45b62}
.slot b{font-size:17px;color:#14264e}.muted{font-size:12px;color:#718097}
div.stButton>button{border-radius:10px;font-weight:700}
</style>
""", unsafe_allow_html=True)

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def initialize():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS parking(
        slot INTEGER PRIMARY KEY, vehicle_number TEXT, owner_name TEXT, phone TEXT,
        vehicle_type TEXT, entry_time TEXT, status TEXT NOT NULL DEFAULT 'Available')""")
        for n in range(1,TOTAL+1):
            con.execute("INSERT OR IGNORE INTO parking(slot,status) VALUES(?,'Available')",(n,))
        con.commit()

def records():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM parking ORDER BY slot",con)

def enter(slot, number, owner, phone, kind):
    with connect() as con:
        con.execute("""UPDATE parking SET vehicle_number=?,owner_name=?,phone=?,
        vehicle_type=?,entry_time=?,status='Occupied' WHERE slot=? AND status='Available'""",
        (number.upper().strip(),owner.strip(),phone.strip(),kind,
         datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"),slot))
        con.commit()

def leave(slot):
    with connect() as con:
        con.execute("""UPDATE parking SET vehicle_number=NULL,owner_name=NULL,phone=NULL,
        vehicle_type=NULL,entry_time=NULL,status='Available' WHERE slot=?""",(slot,))
        con.commit()

initialize()
st.sidebar.markdown("## 🚗 SmartPark")
st.sidebar.caption("Parking Management System")
page=st.sidebar.radio("NAVIGATION",["Dashboard","Vehicle Entry","Vehicle Exit","Parking Records","About Project"])
st.sidebar.markdown("---")
st.sidebar.caption("10 Slots • Python • Streamlit • SQLite")

df=records()
occupied=int((df.status=="Occupied").sum())
available=TOTAL-occupied
percent=int(occupied/TOTAL*100)

if page=="Dashboard":
    st.markdown('<div class="hero"><h1>🚘 Smart Parking Management</h1><p>Manage your 10-slot parking area with a simple live dashboard.</p></div>',unsafe_allow_html=True)
    cols=st.columns(4)
    for col,label,value,emoji in zip(cols,["TOTAL SLOTS","AVAILABLE","OCCUPIED","OCCUPANCY"],[TOTAL,available,occupied,f"{percent}%"],["🅿️","🟢","🔴","📊"]):
        col.markdown(f'<div class="metric"><div class="ml">{emoji} {label}</div><div class="mv">{value}</div></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.4,1])
    with left:
        st.subheader("🅿️ Live Parking Slots")
        st.caption("Green = Available  |  Red = Occupied")
        for start in range(0,TOTAL,2):
            pair=st.columns(2)
            for j,col in enumerate(pair):
                n=start+j+1
                r=df[df.slot==n].iloc[0]
                free=r.status=="Available"
                detail="Ready for vehicle" if free else f"{r.vehicle_number} • {r.vehicle_type}"
                col.markdown(f'<div class="slot {"free" if free else "busy"}"><b>Slot {n:02d}</b><br>{"🟢 AVAILABLE" if free else "🔴 OCCUPIED"}<div class="muted">{detail}</div></div>',unsafe_allow_html=True)
    with right:
        st.subheader("📈 Parking Summary")
        st.bar_chart(pd.DataFrame({"Slots":[available,occupied]},index=["Available","Occupied"]))
        st.progress(percent/100,text=f"{percent}% capacity used")
        st.info("Use Vehicle Entry to park a vehicle and Vehicle Exit to release a slot.")

elif page=="Vehicle Entry":
    st.title("➕ Vehicle Entry")
    free=df[df.status=="Available"].slot.tolist()
    if not free:
        st.error("All 10 parking slots are occupied.")
    else:
        with st.form("entry",clear_on_submit=True):
            a,b=st.columns(2)
            slot=a.selectbox("Available Parking Slot",free)
            number=a.text_input("Vehicle Number",placeholder="MH11AB1234")
            owner=a.text_input("Owner Name")
            phone=b.text_input("Mobile Number",placeholder="10-digit number")
            kind=b.selectbox("Vehicle Type",["Two Wheeler","Four Wheeler","Other"])
            submit=st.form_submit_button("🚗 Confirm Vehicle Entry",use_container_width=True)
            if submit:
                if not number.strip() or not owner.strip() or not phone.strip():
                    st.error("Please fill all fields.")
                elif not phone.strip().isdigit() or len(phone.strip())!=10:
                    st.error("Enter a valid 10-digit mobile number.")
                elif len(number.strip())<5:
                    st.error("Enter a valid vehicle number.")
                else:
                    enter(slot,number,owner,phone,kind)
                    st.success(f"{number.upper()} assigned to Slot {slot:02d}.")
                    st.rerun()

elif page=="Vehicle Exit":
    st.title("🚙 Vehicle Exit")
    busy=df[df.status=="Occupied"]
    if busy.empty:
        st.success("No vehicles are currently parked.")
    else:
        choices={f"Slot {int(r.slot):02d} — {r.vehicle_number} ({r.vehicle_type})":int(r.slot) for r in busy.itertuples()}
        with st.form("exit"):
            label=st.selectbox("Select vehicle / slot",list(choices))
            confirm=st.checkbox("I confirm this vehicle is exiting.")
            submit=st.form_submit_button("Complete Vehicle Exit",use_container_width=True)
            if submit:
                if confirm:
                    n=choices[label]; leave(n); st.success(f"Slot {n:02d} is now available."); st.rerun()
                else: st.warning("Please confirm vehicle exit.")

elif page=="Parking Records":
    st.title("📋 Parking Records")
    view=df.copy()
    view["slot"]=view.slot.map(lambda x:f"Slot {x:02d}")
    view=view.rename(columns={"slot":"Parking Slot","vehicle_number":"Vehicle Number","owner_name":"Owner Name","phone":"Mobile Number","vehicle_type":"Vehicle Type","entry_time":"Entry Time","status":"Status"})
    st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("⬇️ Download CSV",view.to_csv(index=False).encode("utf-8"),"smart_parking_records.csv","text/csv")

else:
    st.title("ℹ️ About the Project")
    st.markdown("""
**Smart Parking Management System** is a Python-based mini project for managing 10 parking slots.

### Objectives
- Show available and occupied slots.
- Register vehicle entry details and assign a slot.
- Record vehicle exit and make the slot available.
- Save parking information in an SQLite database.
- Display and download parking records.

### Technologies
- **Python:** Main programming language
- **Streamlit:** Web user interface
- **SQLite:** Local database
- **Pandas:** Parking record display and CSV export

### Workflow
1. Check slot availability on Dashboard.
2. Register the vehicle on Vehicle Entry.
3. The slot status changes to Occupied.
4. Confirm exit on Vehicle Exit.
5. The slot becomes Available again.

### Project Scope
This is an academic software demonstration. Vehicle entry and exit are manual; physical sensors, automatic number-plate recognition and online payments are not included.
""")

st.markdown("---")
st.caption("Smart Parking Management System • Mini Project • 10 Parking Slots")
