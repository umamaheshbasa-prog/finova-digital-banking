import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from database import (
    init_db,
    add_transaction,
    get_transactions,
    get_balance,
    save_budget,
    get_budgets,
    get_category_expenses
)

from auth import register_user, login_user
from ml_model import predict_next_month_expense


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Finova | Digital Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# ==========================================
# CUSTOM CSS DESIGN
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #F5F8FC;
    color: #172B4D;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E8EDF5;
}

[data-testid="stSidebar"] h1 {
    color: #1769E0;
    font-weight: 800;
}

h1, h2, h3 {
    color: #172B4D;
    font-weight: 700;
}

p {
    color: #718096;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E8EDF5;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(30, 60, 100, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #718096;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #172B4D;
    font-weight: 800;
}

.stButton > button {
    background: #1769E0;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1.2rem;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #1055BB;
    color: white;
    border: none;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
    background-color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E8EDF5;
    border-radius: 12px;
    overflow: hidden;
}

.hero-card {
    background: linear-gradient(120deg, #1769E0, #438DF2);
    color: white;
    padding: 30px;
    border-radius: 20px;
    margin-bottom: 25px;
    box-shadow: 0 10px 25px rgba(23, 105, 224, 0.16);
}

.hero-card h2 {
    color: white;
    font-size: 28px;
    margin-bottom: 5px;
}

.hero-card p {
    color: #EAF2FF;
}

.hero-balance {
    color: white;
    font-size: 36px;
    font-weight: 800;
    margin-top: 12px;
}

.section-heading {
    font-size: 20px;
    font-weight: 700;
    color: #172B4D;
    margin: 20px 0 15px 0;
}

.auth-card {
    background: white;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #E8EDF5;
    box-shadow: 0 5px 25px rgba(30, 60, 100, 0.06);
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}

footer {
    visibility: hidden;
}

/* =====================================
   FINOVA DARK BLUE GRADIENT LOGIN THEME
===================================== */

.stApp {
    background: linear-gradient(
        135deg,
        #071426 0%,
        #102b50 45%,
        #123e72 100%
    );
    color: #f1f5f9;
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #071426 0%,
        #102b50 45%,
        #123e72 100%
    );
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    padding-top: 2rem;
}

/* HERO BANNER */

.hero-card {
    background: linear-gradient(
        120deg,
        #0755b5,
        #087fc9,
        #12b8c9
    );
    padding: 45px;
    border-radius: 22px;
    color: white;
    margin-bottom: 35px;
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.25);
}

.hero-card h2 {
    color: white;
    font-size: 38px;
    font-weight: 800;
}

.hero-card p {
    color: #e0f2fe;
    font-size: 17px;
}

.hero-balance {
    font-size: 30px;
    font-weight: 800;
    margin: 20px 0;
}

/* AUTH CARD */

.auth-card {
    background: rgba(10, 30, 58, 0.85);
    border: 1px solid rgba(125, 211, 252, 0.25);
    border-radius: 20px;
    padding: 25px;
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.25);
}

/* TEXT */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp p,
.stApp label,
.stApp li {
    color: #f1f5f9;
}

/* INPUT FIELDS */

.stTextInput input {
    background-color: #142b47;
    color: white;
    border: 1px solid #41658c;
    border-radius: 10px;
}

.stTextInput input:focus {
    border-color: #22d3ee;
    box-shadow: 0 0 0 1px #22d3ee;
}

/* BUTTONS */

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(
        90deg,
        #0878e8,
        #06b6d4
    );
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 12px;
    transition: 0.3s;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: linear-gradient(
        90deg,
        #06b6d4,
        #0878e8
    );
    color: white;
    border: none;
}

/* TABS */

.stTabs [data-baseweb="tab"] {
    color: #dbeafe;
}

.stTabs [aria-selected="true"] {
    color: #22d3ee !important;
}

/* FORM */

[data-testid="stForm"] {
    background: rgba(10, 30, 58, 0.65);
    border: 1px solid #35577c;
    border-radius: 15px;
    padding: 20px;
}

/* DIVIDERS */

hr {
    border-color: rgba(148, 163, 184, 0.25);
}


/* =====================================
   FINOVA GLOBAL DARK GRADIENT FIX
===================================== */

/* DARK SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #071426,
        #102b50,
        #123e72
    ) !important;
}

[data-testid="stSidebar"] * {
    color: #eaf4ff !important;
}

/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,0.05);
    border-radius: 9px;
    padding: 8px;
    margin-bottom: 5px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(34,211,238,0.18);
}

/* DASHBOARD CARDS */

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #102b50,
        #174875
    ) !important;
    padding: 20px !important;
    border-radius: 15px !important;
    border: 1px solid rgba(125,211,252,0.25) !important;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #ffffff !important;
}

/* BORDERED CONTAINERS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(12,35,65,0.85) !important;
    border: 1px solid rgba(125,211,252,0.25) !important;
    border-radius: 15px !important;
}

/* MAIN PAGE TEXT */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] p,
[data-testid="stMain"] label {
    color: #f1f5f9;
}

/* DATA TABLE */

[data-testid="stDataFrame"] {
    background: #102b50;
    border-radius: 12px;
}

/* SELECT BOX */

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #142b47;
    color: white;
    border-color: #41658c;
}

/* PROGRESS BAR */

.stProgress > div > div {
    background-color: #06b6d4;
}

/* DOWNLOAD BUTTON */

.stDownloadButton button {
    background: linear-gradient(
        90deg,
        #0878e8,
        #06b6d4
    );
    color: white;
    border: none;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def heading(title, subtitle):
    st.title(title)
    st.caption(subtitle)


def format_currency(value):
    return f"₹{value:,.2f}"



# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

if st.session_state.user is None:

    st.markdown("""
    <div class="hero-card">
        <p>WELCOME TO FINOVA BANKING</p>
        <h2>Banking Beyond Limits.</h2>
        <div class="hero-balance">
            Your Money. Your Future.
        </div>
        <p>
            Manage your personal finances,
            track expenses and achieve your goals.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 1])

    with left:

        st.markdown("## Secure Digital Banking")

        st.markdown("""
        Your complete financial management platform.

        - 💳 Personal finance management
        - 📊 Smart financial dashboard
        - 📈 Income and expense analysis
        - 🤖 AI expense prediction
        - 🔐 Secure account authentication
        - 📄 Downloadable financial reports
        """)

        st.markdown("""
        <div style="
            background:rgba(34,211,238,0.08);
            border:1px solid rgba(34,211,238,0.25);
            padding:20px;
            border-radius:15px;
            margin-top:25px;
        ">
            <h3 style="color:#67e8f9;">
                Your finances. One platform.
            </h3>
            <p style="color:#dbeafe;">
                Take control of your financial future
                with Finova.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.markdown(
            '<div class="auth-card">',
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(
            ["Login", "Create Account"]
        )

        with login_tab:

            st.subheader("Welcome Back")

            st.caption("Sign in to access your Finova account.")

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                login_button = st.form_submit_button(
                    "Sign In",
                    use_container_width=True
                )

                if login_button:

                    success, result = login_user(
                        email,
                        password
                    )

                    if success:

                        st.session_state.user = result

                        st.rerun()

                    else:

                        st.error(result)

        with register_tab:

            st.subheader("Create Your Account")

            st.caption("Join Finova and manage your finances.")

            with st.form("register_form"):

                username = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Create a password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Confirm your password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_button:

                    if password != confirm_password:

                        st.error("Passwords do not match.")

                    else:

                        success, message = register_user(
                            username,
                            email,
                            password
                        )

                        if success:

                            st.success(message)

                        else:

                            st.error(message)

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

# ==========================================
# LOGGED-IN DASHBOARD
# ==========================================

else:

    user = st.session_state.user
    user_id = user["id"]

    balance_data = get_balance(user_id)

    income = balance_data["income"]
    expense = balance_data["expense"]
    balance = balance_data["balance"]

    transactions = get_transactions(user_id)

    # SIDEBAR

    with st.sidebar:

        st.title("🏦 FINOVA")

        st.caption("PERSONAL BANKING")

        st.divider()

        st.markdown("### Navigation")

        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Add Transaction",
                "Transaction History",
                "Budget Management",
                "Expense Analysis",
                "AI Expense Prediction",
                "Smart Financial Insights",
            ],
            label_visibility="collapsed"
        )

        st.divider()

        st.markdown("### Account")
        st.write(f"👤 {user['username']}")
        st.caption(user["email"])

        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

        st.divider()
        st.caption("Finova Banking v1.0")
        st.caption("Educational demonstration only.")


        
    # ======================================
    # DASHBOARD
    # ======================================
    if page == "Dashboard":

        heading(
            "Dashboard",
            "Here is your personal financial overview."
        )

        st.markdown(f"""
        <div class="hero-card">
            <p>WELCOME BACK, {user['username'].upper()}</p>
            <h2>Your Available Balance</h2>
            <div class="hero-balance">
                ₹{balance:,.2f}
            </div>
            <p>Keep track of your financial journey.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            '<div class="section-heading">Financial Summary</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "💰 Total Income",
            format_currency(income)
        )

        col2.metric(
            "💸 Total Expenses",
            format_currency(expense)
        )

        col3.metric(
            "🏦 Net Balance",
            format_currency(balance)
        )

        st.markdown(
            '<div class="section-heading">Financial Analytics</div>',
            unsafe_allow_html=True
        )

        chart_col, details_col = st.columns([1.5, 1])

        with chart_col:

            st.markdown("#### Income vs Expenses")

            if income > 0 or expense > 0:

                fig, ax = plt.subplots(figsize=(7, 4))

                ax.bar(
                    ["Income", "Expenses"],
                    [income, expense],
                    width=0.5
                )

                ax.set_ylabel("Amount (₹)")
                ax.set_facecolor("#FFFFFF")
                fig.patch.set_facecolor("#FFFFFF")
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.grid(axis="y", alpha=0.15)

                st.pyplot(fig)
                plt.close(fig)

            else:
                st.info("Add transactions to see your financial chart.")

        with details_col:

            st.markdown("#### Account Overview")

            st.markdown(
                f"**Total Transactions:** {len(transactions)}"
            )

            st.markdown(
                f"**Total Income:** {format_currency(income)}"
            )

            st.markdown(
                f"**Total Expenses:** {format_currency(expense)}"
            )

            st.markdown(
                f"**Available Balance:** {format_currency(balance)}"
            )

        st.markdown(
            '<div class="section-heading">Recent Transactions</div>',
            unsafe_allow_html=True
        )

        if transactions:

            df = pd.DataFrame(transactions)

            st.dataframe(
                df.head(5),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No transactions yet. Start by adding your first transaction."
            )


    # ======================================
    # ADD TRANSACTION
    # ======================================

    elif page == "Add Transaction":

        heading(
            "Add Transaction",
            "Record your income and expenses."
        )

        with st.container(border=True):

            st.markdown("### Transaction Details")

            with st.form("transaction_form"):

                transaction_type = st.selectbox(
                    "Transaction Type",
                    ["Income", "Expense"]
                )

                category = st.selectbox(
                    "Category",
                    [
                        "Salary",
                        "Business",
                        "Food",
                        "Shopping",
                        "Transport",
                        "Education",
                        "Bills",
                        "Entertainment",
                        "Healthcare",
                        "Other"
                    ]
                )

                amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.0,
                    step=100.0
                )

                description = st.text_input(
                    "Description",
                    placeholder="Enter transaction details"
                )

                transaction_date = st.date_input(
                    "Transaction Date"
                )

                submit = st.form_submit_button(
                    "Save Transaction",
                    use_container_width=True
                )

                if submit:

                    if amount <= 0:
                        st.error("Enter an amount greater than zero.")

                    else:

                        add_transaction(
                            user_id,
                            transaction_type,
                            category,
                            amount,
                            description,
                            transaction_date.isoformat()
                        )

                        st.success("Transaction saved successfully!")
                        st.rerun()


    # ======================================
    # TRANSACTION HISTORY
    # ======================================

    elif page == "Transaction History":

        heading(
            "Transaction History",
            "View and download your financial records."
        )

        if transactions:

            df = pd.DataFrame(transactions)

            col1, col2 = st.columns(2)

            with col1:

                filter_type = st.selectbox(
                    "Filter by Type",
                    ["All", "Income", "Expense"]
                )

            with col2:

                search = st.text_input(
                    "Search Category",
                    placeholder="Search transactions..."
                )

            filtered_df = df.copy()

            if filter_type != "All":

                filtered_df = filtered_df[
                    filtered_df["transaction_type"] == filter_type
                ]

            if search:

                filtered_df = filtered_df[
                    filtered_df["category"].str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ]

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇ Download Transaction Report",
                data=csv_data,
                file_name="transaction_history.csv",
                mime="text/csv"
            )

        else:

            st.info("No transactions available yet.")



    # ======================================
    # BUDGET MANAGEMENT
    # ======================================

    
    elif page == "Budget Management":

        heading(
            "Budget Management",
            "Plan your monthly spending and monitor your expenses."
        )

        today = pd.Timestamp.today()

        st.markdown("### Select Budget Month")

        selected_month = st.date_input(
            "Choose any date in the required month",
            value=today.date(),
            key="budget_month"
        )

        month = selected_month.strftime("%Y-%m")

        st.divider()

        # CREATE OR UPDATE BUDGET

        st.markdown("### Set Your Monthly Budget")

        with st.container(border=True):

            with st.form("budget_form"):

                budget_category = st.selectbox(
                    "Expense Category",
                    [
                        "Food",
                        "Shopping",
                        "Transport",
                        "Education",
                        "Bills",
                        "Entertainment",
                        "Healthcare",
                        "Other"
                    ]
                )

                budget_amount = st.number_input(
                    "Monthly Budget Amount (₹)",
                    min_value=0.0,
                    step=500.0
                )

                save_button = st.form_submit_button(
                    "Save Budget",
                    use_container_width=True
                )

                if save_button:

                    if budget_amount <= 0:

                        st.error(
                            "Budget amount must be greater than zero."
                        )

                    else:

                        save_budget(
                            user_id,
                            budget_category,
                            budget_amount,
                            month
                        )

                        st.success(
                            f"{budget_category} budget saved successfully!"
                        )

                        st.rerun()

        st.divider()

        # DISPLAY BUDGETS

        st.markdown("### Monthly Budget Overview")

        budgets = get_budgets(user_id, month)

        expenses = get_category_expenses(user_id, month)

        if budgets:

            total_budget = sum(
                item["amount"] for item in budgets
            )

            total_spent = sum(
                expenses.get(item["category"], 0)
                for item in budgets
            )

            remaining = total_budget - total_spent

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Budget",
                format_currency(total_budget)
            )

            col2.metric(
                "Total Spent",
                format_currency(total_spent)
            )

            col3.metric(
                "Remaining Budget",
                format_currency(remaining)
            )

            st.divider()

            st.markdown("### Category-wise Spending")

            for item in budgets:

                category = item["category"]
                budget = item["amount"]
                spent = expenses.get(category, 0)

                remaining_category = budget - spent

                progress = min(
                    spent / budget,
                    1.0
                )

                st.markdown(f"#### {category}")

                st.progress(progress)

                col_a, col_b, col_c = st.columns(3)

                col_a.write(
                    f"Budget: {format_currency(budget)}"
                )

                col_b.write(
                    f"Spent: {format_currency(spent)}"
                )

                col_c.write(
                    f"Remaining: {format_currency(remaining_category)}"
                )

                if spent > budget:

                    st.error(
                        f"Warning: You exceeded your {category} budget!"
                    )

                elif spent >= budget * 0.8:

                    st.warning(
                        f"You have used 80% or more of your {category} budget."
                    )

                else:

                    st.success(
                        f"{category} spending is within budget."
                    )

                st.divider()

            # MONTHLY FINANCIAL REPORT

            st.markdown("### Download Monthly Financial Report")

            report_transactions = pd.DataFrame(transactions)

            if not report_transactions.empty:

                report_transactions["transaction_date"] = pd.to_datetime(
                    report_transactions["transaction_date"],
                    errors="coerce"
                )

                report_transactions["amount"] = pd.to_numeric(
                    report_transactions["amount"],
                    errors="coerce"
                ).fillna(0)

                report_transactions = report_transactions[
                    report_transactions["transaction_date"].dt.strftime(
                        "%Y-%m"
                    ) == month
                ]

                income = report_transactions.loc[
                    report_transactions["transaction_type"] == "Income",
                    "amount"
                ].sum()

                monthly_expenses = report_transactions.loc[
                    report_transactions["transaction_type"] == "Expense",
                    "amount"
                ].sum()

            else:

                income = 0
                monthly_expenses = 0

            net_savings = income - monthly_expenses

            report_rows = [
                {
                    "Report": "Monthly Summary",
                    "Category": "Total Income",
                    "Amount": income
                },
                {
                    "Report": "Monthly Summary",
                    "Category": "Total Expenses",
                    "Amount": monthly_expenses
                },
                {
                    "Report": "Monthly Summary",
                    "Category": "Net Savings",
                    "Amount": net_savings
                }
            ]

            for item in budgets:

                category = item["category"]
                budget = item["amount"]
                spent = expenses.get(category, 0)

                report_rows.append({
                    "Report": "Budget Summary",
                    "Category": category,
                    "Amount": spent,
                    "Budget": budget,
                    "Spent": spent,
                    "Remaining": budget - spent,
                    "Status": (
                        "Exceeded"
                        if spent > budget
                        else "Within Budget"
                    )
                })

            report_df = pd.DataFrame(report_rows)

            csv_report = report_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="⬇ Download Monthly Financial Report",
                data=csv_report,
                file_name=f"Finova_Report_{month}.csv",
                mime="text/csv",
                use_container_width=True
            )

            # ======================================
            # PDF FINANCIAL REPORT
            # ======================================

            pdf_buffer = BytesIO()

            pdf = SimpleDocTemplate(
                pdf_buffer,
                pagesize=A4
            )

            styles = getSampleStyleSheet()

            elements = []

            elements.append(
                Paragraph(
                    "FINOVA - MONTHLY FINANCIAL REPORT",
                    styles["Title"]
                )
            )

            elements.append(Spacer(1, 20))

            elements.append(
                Paragraph(
                    f"Report Month: {month}",
                    styles["Normal"]
                )
            )

            elements.append(Spacer(1, 20))

            # FINANCIAL SUMMARY

            financial_data = [
                ["Financial Details", "Amount (INR)"],
                ["Total Income", f"Rs. {income:,.2f}"],
                ["Total Expenses", f"Rs. {monthly_expenses:,.2f}"],
                ["Net Savings", f"Rs. {net_savings:,.2f}"]
            ]

            financial_table = Table(financial_data)

            financial_table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 8),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT")
                ])
            )

            elements.append(financial_table)

            elements.append(Spacer(1, 25))

            # CATEGORY-WISE BUDGET DETAILS

            elements.append(
                Paragraph(
                    "Category-wise Budget Details",
                    styles["Heading2"]
                )
            )

            budget_data = [
                ["Category", "Budget", "Spent", "Remaining"]
            ]

            for item in budgets:

                category = item["category"]
                budget = item["amount"]
                spent = expenses.get(category, 0)

                budget_data.append([
                    category,
                    f"Rs. {budget:,.2f}",
                    f"Rs. {spent:,.2f}",
                    f"Rs. {budget - spent:,.2f}"
                ])

            budget_table = Table(
                budget_data,
                repeatRows=1
            )

            budget_table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 7),
                    ("FONTSIZE", (0, 0), (-1, -1), 8)
                ])
            )

            elements.append(budget_table)

            elements.append(Spacer(1, 25))

            elements.append(
                Paragraph(
                    "Educational Demonstration Only - Dummy Data",
                    styles["Italic"]
                )
            )

            # GENERATE PDF

            pdf.build(elements)

            # DOWNLOAD PDF

            st.download_button(
                label="⬇ Download PDF Financial Report",
                data=pdf_buffer.getvalue(),
                file_name=f"Finova_Report_{month}.pdf",
                mime="application/pdf",
                use_container_width=True
            )


        else:

            st.info(
                "No budgets created for this month. "
                "Set your first monthly budget above."
            )

    # ======================================
    # EXPENSE ANALYSIS
    # ======================================

    elif page == "Expense Analysis":

        heading(
            "Expense Analysis",
            "Understand your income, expenses and spending patterns."
        )

        transactions = get_transactions(user_id)

        if transactions:

            df = pd.DataFrame(transactions)

            df["transaction_date"] = pd.to_datetime(
                df["transaction_date"],
                errors="coerce"
            )

            df["amount"] = pd.to_numeric(
                df["amount"],
                errors="coerce"
            )

            df = df.dropna(
                subset=["transaction_date", "amount"]
            )

            if not df.empty:

                # Income and expense totals
                income = df[
                    df["transaction_type"] == "Income"
                ]["amount"].sum()

                expenses = df[
                    df["transaction_type"] == "Expense"
                ]["amount"].sum()

                st.markdown("### Financial Summary")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Income",
                    format_currency(income)
                )

                col2.metric(
                    "Total Expenses",
                    format_currency(expenses)
                )

                col3.metric(
                    "Net Savings",
                    format_currency(income - expenses)
                )

                st.divider()

                # Category-wise expense chart
                st.markdown("### Category-wise Expenses")

                expense_df = df[
                    df["transaction_type"] == "Expense"
                ]

                if not expense_df.empty:

                    category_data = (
                        expense_df.groupby("category")["amount"]
                        .sum()
                        .reset_index()
                    )

                    fig, ax = plt.subplots(figsize=(9, 4))

                    sns.barplot(
                        data=category_data,
                        x="category",
                        y="amount",
                        ax=ax
                    )

                    ax.set_xlabel("Category")
                    ax.set_ylabel("Amount (₹)")
                    ax.set_title("Expenses by Category")
                    plt.xticks(rotation=30)
                    plt.tight_layout()

                    st.pyplot(fig)
                    plt.close(fig)

                else:
                    st.info("No expense records available.")

                st.divider()

                # Income versus expense chart
                st.markdown("### Income vs Expenses")

                comparison = pd.DataFrame({
                    "Type": ["Income", "Expenses"],
                    "Amount": [income, expenses]
                })

                fig, ax = plt.subplots(figsize=(7, 4))

                sns.barplot(
                    data=comparison,
                    x="Type",
                    y="Amount",
                    ax=ax
                )

                ax.set_ylabel("Amount (₹)")
                ax.set_title("Income and Expense Comparison")

                st.pyplot(fig)
                plt.close(fig)

                st.divider()

                # Monthly spending trend
                st.markdown("### Monthly Financial Trend")

                df["Month"] = (
                    df["transaction_date"]
                    .dt.to_period("M")
                    .astype(str)
                )

                monthly_data = (
                    df.groupby(
                        ["Month", "transaction_type"]
                    )["amount"]
                    .sum()
                    .reset_index()
                )

                if not monthly_data.empty:

                    fig, ax = plt.subplots(figsize=(9, 4))

                    sns.lineplot(
                        data=monthly_data,
                        x="Month",
                        y="amount",
                        hue="transaction_type",
                        marker="o",
                        ax=ax
                    )

                    ax.set_xlabel("Month")
                    ax.set_ylabel("Amount (₹)")
                    ax.set_title("Monthly Income and Expense Trend")
                    plt.xticks(rotation=30)
                    plt.tight_layout()

                    st.pyplot(fig)
                    plt.close(fig)

            else:
                st.info("No valid transaction data available.")

        else:
            st.info(
                "Add some transactions to view your financial analysis."
            )

    # ======================================
    # AI EXPENSE PREDICTION
    # ======================================

    elif page == "AI Expense Prediction":

        heading(
            "AI Expense Prediction",
            "Use Machine Learning to estimate your next month's expenses."
        )

        transactions = get_transactions(user_id)

        if transactions:

            prediction = predict_next_month_expense(
                transactions
            )

            if prediction is not None:

                st.markdown("### Predicted Monthly Expense")

                st.metric(
                    "Estimated Next Month Spending",
                    format_currency(prediction)
                )

                st.success(
                    "Your expense prediction has been generated "
                    "using your previous transaction history."
                )

                st.info(
                    "This is an estimate based on historical data, "
                    "not a guaranteed future expense."
                )

            else:

                st.warning(
                    "At least 6 months of expense history is required "
                    "to generate a prediction."
                )

                st.info(
                    "Continue adding your monthly expenses. "
                    "The prediction feature will become available "
                    "when enough historical data is collected."
                )

        else:

            st.info(
                "Please add transactions to generate an expense prediction."
            )


    elif page == "Smart Financial Insights":

        heading(
            "Smart Financial Insights",
            "Understand your spending habits and improve your savings."
        )

        # GET USER TRANSACTIONS

        transactions = get_transactions(user_id)

        if transactions:

            df = pd.DataFrame(transactions)

            df["amount"] = pd.to_numeric(
                df["amount"],
                errors="coerce"
            ).fillna(0)

            df["transaction_date"] = pd.to_datetime(
                df["transaction_date"],
                errors="coerce"
            )

            current_month = pd.Timestamp.today().strftime("%Y-%m")

            monthly_df = df[
                df["transaction_date"].dt.strftime("%Y-%m")
                == current_month
            ]

            income = monthly_df.loc[
                monthly_df["transaction_type"] == "Income",
                "amount"
            ].sum()

            expenses = monthly_df.loc[
                monthly_df["transaction_type"] == "Expense",
                "amount"
            ].sum()

            savings = income - expenses

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Monthly Income",
                format_currency(income)
            )

            col2.metric(
                "Monthly Expenses",
                format_currency(expenses)
            )

            col3.metric(
                "Monthly Savings",
                format_currency(savings)
            )

            st.divider()

            st.markdown("### Your Financial Suggestions")

            # SAVINGS INSIGHT

            if income > 0:

                savings_rate = (savings / income) * 100

                if savings_rate >= 20:

                    st.success(
                        f"Great! You are saving {savings_rate:.1f}% "
                        "of your monthly income."
                    )

                elif savings_rate > 0:

                    st.info(
                        f"Your savings rate is {savings_rate:.1f}%. "
                        "Try to increase your monthly savings."
                    )

                else:

                    st.warning(
                        "Your expenses are equal to or greater than "
                        "your income. Review your spending."
                    )

            else:

                st.info(
                    "Add monthly income transactions to calculate "
                    "your savings rate."
                )

            # EXPENSE INSIGHT

            if expenses > 0:

                expense_categories = monthly_df[
                    monthly_df["transaction_type"] == "Expense"
                ].groupby("category")["amount"].sum()

                if not expense_categories.empty:

                    highest_category = expense_categories.idxmax()

                    highest_amount = expense_categories.max()

                    percentage = (
                        highest_amount / expenses
                    ) * 100

                    st.warning(
                        f"Your highest spending category is "
                        f"{highest_category}: "
                        f"{format_currency(highest_amount)} "
                        f"({percentage:.1f}% of expenses)."
                    )

            else:

                st.info(
                    "No expenses recorded for this month."
                )

            # BUDGET INSIGHT

            st.markdown("### Budget Recommendations")

            budgets = get_budgets(user_id, current_month)

            category_expenses = get_category_expenses(
                user_id,
                current_month
            )

            if budgets:

                for budget_item in budgets:

                    category = budget_item["category"]

                    budget = budget_item["amount"]

                    spent = category_expenses.get(
                        category,
                        0
                    )

                    if spent > budget:

                        st.error(
                            f"{category}: You exceeded your budget by "
                            f"{format_currency(spent - budget)}."
                        )

                    elif spent >= budget * 0.8:

                        st.warning(
                            f"{category}: You have used more than "
                            "80% of your budget."
                        )

                    else:

                        st.success(
                            f"{category}: Your spending is within budget."
                        )

            else:

                st.info(
                    "Create monthly budgets to receive budget recommendations."
                )

            st.divider()

            st.caption(
                "Insights are generated from your transaction history. "
                "They are educational suggestions, not financial advice."
            )

        else:

            st.info(
                "Add some transactions to generate your Smart Financial Insights."
            )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "© 2026 Finova | Digital Banking & Personal Finance Platform "
    "| Educational Demo | Dummy Data Only"
)
