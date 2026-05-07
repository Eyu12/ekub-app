import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import random
import json
import os

# ═══════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════
st.set_page_config(
    page_title="ዕቁብ — Ekub App",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════
# CUSTOM CSS
# ═══════════════════════════════════════
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1D9E75;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1.2rem;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        text-align: center;
    }
    .paid-badge {
        background: #d4edda;
        color: #155724;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }
    .pending-badge {
        background: #f8d7da;
        color: #721c24;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }
    .winner-card {
        background: linear-gradient(135deg, #1D9E75, #0F6E56);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════
# DATA STORAGE (JSON file)
# ═══════════════════════════════════════
DATA_FILE = "ekub_data.json"

def load_data():
    """Load data from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "groups": {},
        "current_group": None
    }

def save_data(data):
    """Save data to JSON file"""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)

# Load data
if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

# ═══════════════════════════════════════
# HEADER
# ═══════════════════════════════════════
st.markdown('<div class="main-header">🤝 ዕቁብ — Ekub App</div>',
            unsafe_allow_html=True)
st.markdown('<div class="sub-header">Traditional Ethiopian Rotating Savings — Digitized</div>',
            unsafe_allow_html=True)
st.markdown("---")

# ═══════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════
with st.sidebar:
    st.markdown("### 🤝 ዕቁብ Menu")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Home",
         "➕ Create Group",
         "👥 Manage Members",
         "💰 Record Payment",
         "🎲 Run Lottery",
         "📊 Dashboard"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Group selector
    if data["groups"]:
        st.markdown("### 📁 Select Group")
        group_names = list(data["groups"].keys())
        selected = st.selectbox(
            "Group",
            group_names,
            label_visibility="collapsed"
        )
        data["current_group"] = selected
        save_data(data)
    else:
        st.info("No groups yet!\nCreate one to start.")

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.info("Built with ❤️ for\nEthiopian communities\nby Eyayaw Zewdu")

# ═══════════════════════════════════════
# HOME PAGE
# ═══════════════════════════════════════
if page == "🏠 Home":
    if not data["groups"]:
        st.markdown("""
        <div style='text-align:center; padding: 3rem;'>
            <h2>Welcome to ዕቁብ App! 🤝</h2>
            <p style='font-size:1.1rem; color:#666;'>
                Manage your traditional Ethiopian Ekub savings group digitally.
                Track payments, run lotteries, and never miss a round!
            </p>
            <p style='font-size:1.5rem;'>👈 Create your first group to get started!</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        group = data["groups"][data["current_group"]]
        members = group.get("members", [])
        contribution = group.get("contribution_amount", 0)
        current_round = group.get("current_round", 1)
        total_rounds = len(members)

        st.markdown(f"## 🏠 {data['current_group']}")
        st.markdown(f"Round **{current_round}** of **{total_rounds}**")

        # KPI Metrics
        col1, col2, col3, col4 = st.columns(4)

        paid_this_round = sum(
            1 for m in members
            if str(current_round) in m.get("payments", {})
            and m["payments"][str(current_round)] == "paid"
        )
        total_collected = paid_this_round * contribution
        pending = len(members) - paid_this_round
        payout_amount = len(members) * contribution

        with col1:
            st.metric("👥 Members", len(members))
        with col2:
            st.metric("✅ Paid This Round", paid_this_round)
        with col3:
            st.metric("⏳ Pending", pending)
        with col4:
            st.metric("💰 Total Collected", f"{total_collected:,} ETB")

        st.markdown("---")

        # Next recipient
        winners = group.get("winners", {})
        if str(current_round) in winners:
            winner_name = winners[str(current_round)]
            st.markdown(f"""
            <div class='winner-card'>
                <h2>🏆 Round {current_round} Recipient</h2>
                <h1>{winner_name}</h1>
                <h3>Receives {payout_amount:,} ETB</h3>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning(f"⚠️ No recipient selected for Round {current_round} yet! Go to 🎲 Run Lottery.")

        st.markdown("---")

        # Members payment status
        st.markdown("### 👥 Members Payment Status")
        for member in members:
            col1, col2, col3 = st.columns([3, 2, 2])
            payment_status = member.get("payments", {}).get(
                str(current_round), "pending"
            )
            with col1:
                st.write(f"👤 **{member['name']}**")
            with col2:
                st.write(f"{contribution:,} ETB")
            with col3:
                if payment_status == "paid":
                    st.markdown("<span class='paid-badge'>✅ Paid</span>",
                                unsafe_allow_html=True)
                else:
                    st.markdown("<span class='pending-badge'>⏳ Pending</span>",
                                unsafe_allow_html=True)

        st.markdown("---")

        # Turn schedule
        st.markdown("### 📅 Turn Schedule")
        if winners:
            schedule_data = []
            for round_num in range(1, total_rounds + 1):
                recipient = winners.get(str(round_num), "Not selected")
                status = "✅ Done" if round_num < current_round else \
                         "🔵 Current" if round_num == current_round else \
                         "⏳ Upcoming"
                schedule_data.append({
                    "Round": round_num,
                    "Recipient": recipient,
                    "Amount (ETB)": f"{payout_amount:,}",
                    "Status": status
                })
            schedule_df = pd.DataFrame(schedule_data)
            st.dataframe(schedule_df, use_container_width=True,
                         hide_index=True)

# ═══════════════════════════════════════
# CREATE GROUP
# ═══════════════════════════════════════
elif page == "➕ Create Group":
    st.markdown("## ➕ Create New Ekub Group")
    st.markdown("Set up your group details below:")

    with st.form("create_group_form"):
        col1, col2 = st.columns(2)

        with col1:
            group_name = st.text_input(
                "Group Name",
                placeholder="e.g. Arba Minch Friends Ekub"
            )
            contribution = st.number_input(
                "Contribution per Round (ETB)",
                min_value=100,
                max_value=1000000,
                value=1000,
                step=100
            )

        with col2:
            frequency = st.selectbox(
                "Payment Frequency",
                ["Daily", "Weekly", "Monthly", "Every 2 weeks"]
            )
            start_date = st.date_input(
                "Start Date",
                value=date.today()
            )

        description = st.text_area(
            "Group Description (optional)",
            placeholder="e.g. Work colleagues savings group"
        )

        submitted = st.form_submit_button(
            "✅ Create Group",
            use_container_width=True,
            type="primary"
        )

        if submitted:
            if not group_name:
                st.error("Please enter a group name!")
            elif group_name in data["groups"]:
                st.error("A group with this name already exists!")
            else:
                data["groups"][group_name] = {
                    "name": group_name,
                    "contribution_amount": contribution,
                    "frequency": frequency,
                    "start_date": str(start_date),
                    "description": description,
                    "members": [],
                    "current_round": 1,
                    "winners": {},
                    "created_at": str(datetime.now())
                }
                data["current_group"] = group_name
                save_data(data)
                st.success(f"✅ Group '{group_name}' created successfully!")
                st.balloons()

# ═══════════════════════════════════════
# MANAGE MEMBERS
# ═══════════════════════════════════════
elif page == "👥 Manage Members":
    st.markdown("## 👥 Manage Members")

    if not data["groups"]:
        st.warning("Please create a group first!")
    else:
        group = data["groups"][data["current_group"]]
        members = group.get("members", [])

        # Add member form
        st.markdown("### ➕ Add New Member")
        with st.form("add_member_form"):
            col1, col2 = st.columns(2)
            with col1:
                member_name = st.text_input(
                    "Full Name",
                    placeholder="e.g. Almaz Lemma"
                )
            with col2:
                member_phone = st.text_input(
                    "Phone Number",
                    placeholder="e.g. 0911234567"
                )

            add_submitted = st.form_submit_button(
                "➕ Add Member",
                use_container_width=True,
                type="primary"
            )

            if add_submitted:
                if not member_name:
                    st.error("Please enter member name!")
                elif any(m["name"] == member_name for m in members):
                    st.error("Member already exists!")
                else:
                    members.append({
                        "name": member_name,
                        "phone": member_phone,
                        "payments": {},
                        "joined_at": str(datetime.now())
                    })
                    group["members"] = members
                    save_data(data)
                    st.success(f"✅ {member_name} added successfully!")
                    st.rerun()

        st.markdown("---")

        # Members list
        st.markdown(f"### 👥 Current Members ({len(members)})")

        if not members:
            st.info("No members yet. Add your first member above!")
        else:
            for i, member in enumerate(members):
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                with col1:
                    st.write(f"👤 **{member['name']}**")
                with col2:
                    st.write(f"📱 {member.get('phone', 'N/A')}")
                with col3:
                    total_paid = sum(
                        1 for v in member.get("payments", {}).values()
                        if v == "paid"
                    )
                    st.write(f"✅ {total_paid} rounds paid")
                with col4:
                    if st.button("🗑️", key=f"del_{i}",
                                 help=f"Remove {member['name']}"):
                        members.pop(i)
                        group["members"] = members
                        save_data(data)
                        st.rerun()

# ═══════════════════════════════════════
# RECORD PAYMENT
# ═══════════════════════════════════════
elif page == "💰 Record Payment":
    st.markdown("## 💰 Record Payment")

    if not data["groups"]:
        st.warning("Please create a group first!")
    elif not data["groups"][data["current_group"]]["members"]:
        st.warning("Please add members first!")
    else:
        group = data["groups"][data["current_group"]]
        members = group["members"]
        current_round = group["current_round"]
        contribution = group["contribution_amount"]

        st.markdown(f"Recording payments for **Round {current_round}**")
        st.markdown(f"Amount per member: **{contribution:,} ETB**")
        st.markdown("---")

        # Payment status for each member
        st.markdown("### 💳 Update Payment Status")

        for i, member in enumerate(members):
            col1, col2, col3 = st.columns([3, 2, 2])
            payment_status = member.get("payments", {}).get(
                str(current_round), "pending"
            )

            with col1:
                st.write(f"👤 **{member['name']}**")
            with col2:
                if payment_status == "paid":
                    st.markdown("<span class='paid-badge'>✅ Paid</span>",
                                unsafe_allow_html=True)
                else:
                    st.markdown("<span class='pending-badge'>⏳ Pending</span>",
                                unsafe_allow_html=True)
            with col3:
                if payment_status == "pending":
                    if st.button(f"Mark as Paid",
                                 key=f"pay_{i}",
                                 type="primary"):
                        if "payments" not in members[i]:
                            members[i]["payments"] = {}
                        members[i]["payments"][str(current_round)] = "paid"
                        group["members"] = members
                        save_data(data)
                        st.success(f"✅ {member['name']} marked as paid!")
                        st.rerun()
                else:
                    if st.button(f"Mark as Pending",
                                 key=f"unpay_{i}"):
                        members[i]["payments"][str(current_round)] = "pending"
                        group["members"] = members
                        save_data(data)
                        st.rerun()

        st.markdown("---")

        # Round management
        st.markdown("### 🔄 Round Management")
        col1, col2 = st.columns(2)

        paid_count = sum(
            1 for m in members
            if m.get("payments", {}).get(str(current_round)) == "paid"
        )

        with col1:
            st.metric("Paid this round", f"{paid_count}/{len(members)}")

        with col2:
            if paid_count == len(members):
                if st.button("➡️ Move to Next Round",
                             type="primary",
                             use_container_width=True):
                    group["current_round"] = current_round + 1
                    save_data(data)
                    st.success(f"✅ Moved to Round {current_round + 1}!")
                    st.rerun()
            else:
                st.warning(f"⚠️ {len(members) - paid_count} members haven't paid yet!")

# ═══════════════════════════════════════
# RUN LOTTERY
# ═══════════════════════════════════════
elif page == "🎲 Run Lottery":
    st.markdown("## 🎲 Run Lottery")

    if not data["groups"]:
        st.warning("Please create a group first!")
    elif not data["groups"][data["current_group"]]["members"]:
        st.warning("Please add members first!")
    else:
        group = data["groups"][data["current_group"]]
        members = group["members"]
        current_round = group["current_round"]
        winners = group.get("winners", {})
        contribution = group["contribution_amount"]
        payout = len(members) * contribution

        st.markdown(f"### Round {current_round} Lottery")
        st.markdown(f"Prize: **{payout:,} ETB**")

        # Already won members
        already_won = list(winners.values())
        eligible = [m for m in members
                    if m["name"] not in already_won]

        st.markdown(f"**Eligible members:** {len(eligible)}")
        st.markdown(f"**Already received:** {len(already_won)}")

        if str(current_round) in winners:
            st.markdown(f"""
            <div class='winner-card'>
                <h2>🏆 Round {current_round} Winner</h2>
                <h1>🎉 {winners[str(current_round)]} 🎉</h1>
                <h3>Receives {payout:,} ETB</h3>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🔄 Re-run Lottery for This Round"):
                del winners[str(current_round)]
                group["winners"] = winners
                save_data(data)
                st.rerun()
        else:
            if not eligible:
                st.warning("All members have already received!")
            else:
                st.markdown("### 🎯 Eligible Members:")
                for m in eligible:
                    st.write(f"• {m['name']}")

                st.markdown("---")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("#### 🎲 Random Lottery")
                    if st.button("🎲 Draw Winner!",
                                 type="primary",
                                 use_container_width=True):
                        winner = random.choice(eligible)
                        winners[str(current_round)] = winner["name"]
                        group["winners"] = winners
                        save_data(data)
                        st.balloons()
                        st.rerun()

                with col2:
                    st.markdown("#### ✋ Manual Selection")
                    manual_winner = st.selectbox(
                        "Select Winner",
                        [m["name"] for m in eligible]
                    )
                    if st.button("✅ Confirm Selection",
                                 use_container_width=True):
                        winners[str(current_round)] = manual_winner
                        group["winners"] = winners
                        save_data(data)
                        st.success(f"✅ {manual_winner} selected!")
                        st.rerun()

# ═══════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════
elif page == "📊 Dashboard":
    st.markdown("## 📊 Analytics Dashboard")

    if not data["groups"]:
        st.warning("Please create a group first!")
    elif not data["groups"][data["current_group"]]["members"]:
        st.warning("Please add members first!")
    else:
        group = data["groups"][data["current_group"]]
        members = group["members"]
        contribution = group["contribution_amount"]
        current_round = group["current_round"]
        total_rounds = len(members)

        # Overall stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Members", len(members))
        with col2:
            st.metric("Current Round",
                      f"{current_round}/{total_rounds}")
        with col3:
            total_pool = len(members) * contribution
            st.metric("Round Pool", f"{total_pool:,} ETB")
        with col4:
            total_cycled = (current_round - 1) * total_pool
            st.metric("Total Cycled", f"{total_cycled:,} ETB")

        st.markdown("---")

        col1, col2 = st.columns(2)

        # Payment compliance chart
        with col1:
            st.markdown("#### 💰 Payment Compliance by Member")
            compliance_data = []
            for member in members:
                paid = sum(
                    1 for v in member.get("payments", {}).values()
                    if v == "paid"
                )
                compliance_data.append({
                    "Member": member["name"],
                    "Rounds Paid": paid,
                    "Rounds Missed": (current_round - 1) - paid
                })

            if compliance_data:
                comp_df = pd.DataFrame(compliance_data)
                fig1 = px.bar(
                    comp_df,
                    x="Member",
                    y=["Rounds Paid", "Rounds Missed"],
                    title="Payment Compliance",
                    color_discrete_map={
                        "Rounds Paid": "#1D9E75",
                        "Rounds Missed": "#FF6B35"
                    },
                    barmode="stack"
                )
                fig1.update_layout(height=350)
                st.plotly_chart(fig1, use_container_width=True)

        # Round progress
        with col2:
            st.markdown("#### 📅 Round Progress")
            winners = group.get("winners", {})
            round_data = []
            for r in range(1, total_rounds + 1):
                paid = sum(
                    1 for m in members
                    if m.get("payments", {}).get(str(r)) == "paid"
                )
                round_data.append({
                    "Round": f"Round {r}",
                    "Members Paid": paid,
                    "Winner": winners.get(str(r), "TBD")
                })

            round_df = pd.DataFrame(round_data)
            fig2 = px.bar(
                round_df,
                x="Round",
                y="Members Paid",
                title="Members Paid per Round",
                color="Members Paid",
                color_continuous_scale="Teal",
                text="Winner"
            )
            fig2.update_layout(height=350)
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("---")

        # Full summary table
        st.markdown("#### 📋 Full Payment Summary")
        summary_data = []
        for member in members:
            row = {"Member": member["name"]}
            total_paid = 0
            for r in range(1, total_rounds + 1):
                status = member.get(
                    "payments", {}
                ).get(str(r), "—")
                row[f"R{r}"] = "✅" if status == "paid" else \
                               "⏳" if r == current_round else "—"
                if status == "paid":
                    total_paid += 1
            row["Total Paid"] = f"{total_paid} rounds"
            row["Amount Paid"] = f"{total_paid * contribution:,} ETB"
            summary_data.append(row)

        summary_df = pd.DataFrame(summary_data)
        st.dataframe(summary_df, use_container_width=True,
                     hide_index=True)