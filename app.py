import streamlit as st
import pandas as pd
import sqlite3

# -----------------------------------
# PAGE CONFIG
# -----------------------------------
st.set_page_config(page_title="UberEats Dashboard", layout="wide")

# -----------------------------------
# LOAD DATA (VERY IMPORTANT - TOP)
# -----------------------------------
df = pd.read_csv("data/cleaned_Ubereats.csv")
df["rate"] = pd.to_numeric(df["rate"], errors="coerce")

# -----------------------------------
# SQLITE CONNECTION
# -----------------------------------
conn = sqlite3.connect("ubereats.db")
df.to_sql("restaurants_2", conn, if_exists="replace", index=False)

# -----------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------
st.sidebar.title("Select Page")
page = st.sidebar.radio("Go to", ["Main Dashboard", "Q&A Analysis"])

# ===================================
# MAIN DASHBOARD
# ===================================
if page == "Main Dashboard":

    st.title("Uber Eats Dashboard")

    # -------- Filters --------
    st.sidebar.header("Filter Options")

    selected_location = st.sidebar.multiselect(
        "Select Location",
        options=sorted(df["location"].dropna().unique())
    )

    selected_rest_type = st.sidebar.multiselect(
        "Select Restaurant Type",
        options=sorted(df["rest_type"].dropna().unique())
    )

    selected_cuisine = st.sidebar.multiselect(
        "Select Cuisine",
        options=sorted(df["cuisines"].dropna().unique())
    )
    selected_online = st.sidebar.multiselect(
        "Online Order",
        sorted(df["online_order"].dropna().unique())
    )
    selected_book = st.sidebar.multiselect(
        "Table Booking",
        sorted(df["book_table"].dropna().unique())
    )
    selected_rating = st.sidebar.slider(
         "Select Rating",
          min_value=0.0,
          max_value=5.0,
          value=(0.0, 5.0),
          step=0.1
    )
    # -------- Apply Filters --------
    filtered_df = df.copy()

    if selected_location:
        filtered_df = filtered_df[
            filtered_df["location"].isin(selected_location)
        ]

    if selected_rest_type:
        filtered_df = filtered_df[
            filtered_df["rest_type"].isin(selected_rest_type)
        ]

    if selected_cuisine:
        filtered_df = filtered_df[
            filtered_df["cuisines"].isin(selected_cuisine)
        ]
    
    if selected_online:
        filtered_df = filtered_df[filtered_df["online_order"].isin(selected_online)]
    if selected_book:
        filtered_df = filtered_df[filtered_df["book_table"].isin(selected_book)]
    if selected_rating:
        filtered_df = filtered_df[(filtered_df["rate"] >= selected_rating[0]) &(filtered_df["rate"] <= selected_rating[1])]   

    # -------- Display --------
    st.subheader("Filtered Dataset")
    st.dataframe(filtered_df)


# ===================================
# Q&A ANALYSIS PAGE
# ===================================
elif page == "Q&A Analysis":

    st.title("UberEats Business Analysis")

    question = st.selectbox(
        "Select a Question",
        [
            "1.Which Bangalore locations have the highest average restaurant ratings?",
            "2.Which locations are over-saturated with restaurants?",
            "3.Does online ordering improve restaurant ratings?",
            "4.Does table booking correlate with higher ratings?",
            "5.What price range delivers the best customer satisfaction?",
            "6.What is the most common cuisines in Bangalore?",
            "7.Which cuisines receive the highest average ratings?",
            "8.Which Cuisines performing well despite fewer restaurants?",
            "9.What Relationship between cost and rating",
            "10.What is the High demand but lower ratings"
        ]    
    )

    # -------- QUESTION 1 --------
    if question == "1.Which Bangalore locations have the highest average restaurant ratings?":
        query = """SELECT location,
       ROUND(AVG(rate),2) AS avg_rating,
       COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY location
ORDER BY avg_rating DESC;
        """
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    # -------- QUESTION 2 --------
    elif question ==  "2.Which locations are over-saturated with restaurants?":
        query ="""SELECT location,
                         COUNT(*) AS total_restaurants
FROM restaurants_2
GROUP BY location
ORDER BY total_restaurants DESC;
        """
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    # -------- QUESTION 3 --------
    elif question == "3.Does online ordering improve restaurant ratings?":
        query = """
        SELECT online_order,
               ROUND(AVG(rate),2) AS avg_rating,
               COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY online_order;
        """
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    # -------- QUESTION 4 --------
    elif question ==  "4.Does table booking correlate with higher ratings?":
        query = """
        SELECT book_table,
               ROUND(AVG(rate),2) AS avg_rating,
               COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY book_table;
        """
        result = pd.read_sql(query, conn)
        st.dataframe(result)
            # -------- QUESTION 5 --------
    elif question ==  "5.What price range delivers the best customer satisfaction?":
        query = """
       SELECT approx_cost,
              ROUND(AVG(rate),2) AS avg_rating,
              COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY approx_cost
ORDER BY avg_rating DESC;
        """
        result = pd.read_sql(query, conn)
        st.dataframe(result)
            # -------- QUESTION 6--------
    elif question ==   "6.What is the most common cuisines in Bangalore?":
        query = """
        SELECT cuisines,
               COUNT(*) AS total_restaurants
FROM restaurants_2
GROUP BY cuisines
ORDER BY total_restaurants DESC
LIMIT 10;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
            # -------- QUESTION 7--------
    elif question ==   "7.Which cuisines receive the highest average ratings?":
        query = """
        SELECT cuisines,
               ROUND(AVG(rate),2) AS avg_rating,
               COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY cuisines
HAVING COUNT(*) >= 10
ORDER BY avg_rating DESC;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
 # -------- QUESTION 8--------
    elif question == "8.Which Cuisines performing well despite fewer restaurants?":
        query = """
        SELECT cuisines,
               ROUND(AVG(rate),2) AS avg_rating,
               COUNT(*) AS total_restaurants
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY cuisines
HAVING COUNT(*) >= 10
ORDER BY avg_rating DESC;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
 # -------- QUESTION 9--------
    elif question == "9.What Relationship between cost and rating":
        query = """
        SELECT approx_cost,
               ROUND(AVG(rate),2) AS avg_rating
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY approx_cost
ORDER BY approx_cost;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
        # -------- QUESTION 10--------
    elif question ==  "10.What is the High demand but lower ratings":
        query = """
       SELECT location,
              ROUND(AVG(rate),2) AS avg_rating,
              SUM(votes) AS total_votes
FROM restaurants_2
WHERE rate IS NOT NULL
GROUP BY location
HAVING SUM(votes) > 1000
ORDER BY avg_rating ASC;
"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
# -----------------------------------
# CLOSE CONNECTION
# -----------------------------------
conn.close()
import streamlit as st
import pandas as pd
import sqlite3

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/cleaned_orders.csv")
    return df

df = load_data()

# -----------------------------
# SQLite Connection
# -----------------------------
conn = sqlite3.connect(":memory:")
df.to_sql("orders_1", conn, index=False, if_exists="replace")

# -----------------------------
# Sidebar Navigation
# -----------------------------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Q&A Analysis"])

# =============================
# DASHBOARD PAGE
# =============================
if page == "Dashboard":

    st.title("Orders Dashboard")

    # Filters
    restaurant_filter = st.selectbox(
        "Select Restaurant",
        ["All"] + list(df["restaurant_name"].unique())
    )

    payment_filter = st.selectbox(
        "Select Payment Method",
        ["All"] + list(df["payment_method"].unique())
    )

    # Apply filters
    filtered_df = df.copy()

    if restaurant_filter != "All":
        filtered_df = filtered_df[
            filtered_df["restaurant_name"] == restaurant_filter
        ]

    if payment_filter != "All":
        filtered_df = filtered_df[
            filtered_df["payment_method"] == payment_filter
        ]

    # Show filtered data
    st.subheader("Filtered Orders Data")
    st.dataframe(filtered_df)

# =============================
# Q&A ANALYSIS PAGE
# =============================
elif page == "Q&A Analysis":

    st.title("Order Business analysis ")

    question = st.selectbox(
        "Select a Question",
        [
           "1. Which restaurants generate the highest revenue?",
           "2. What is the total revenue generated?",
           "3. What is the monthly revenue trend?",
           "4. Which day of the week has the highest orders?", 
           "5. Does discount usage increase order value?",
           "6. Which payment method is most used?", 
           "7. What is the Revenue by payment method?",
           "8. What is the average order value?",
           "9. what are the Top 5 days with highest revenue?",
           "10. How many orders used discounts vs not?"
        ]
    )

    if question == "1. Which restaurants generate the highest revenue?":
        query = """SELECT restaurant_name,
                          SUM(order_value) AS total_revenue
FROM orders_1
GROUP BY restaurant_name
ORDER BY total_revenue DESC
LIMIT 10;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    elif question == "2. What is the total revenue generated?":
        query = """SELECT SUM(order_value) AS total_revenue FROM orders_1;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    elif question == "3. What is the monthly revenue trend?":
        query = """SELECT
                         strftime('%Y-%m', order_date) AS month,
                         SUM(order_value) AS revenue
FROM orders_1
GROUP BY month
ORDER BY month;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    elif question == "4. Which day of the week has the highest orders?":
        query = """SELECT
                         strftime('%w', order_date) AS day_number,
                         COUNT(*) AS total_orders
FROM orders_1
GROUP BY day_number
ORDER BY total_orders DESC;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)

    elif question == "5. Does discount usage increase order value?":
        query = """SELECT discount_used,
    AVG(order_value) AS avg_order_value,
    SUM(order_value) AS total_revenue
FROM orders_1
GROUP BY discount_used;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
    elif question ==  "6. Which payment method is most used?":
        query = """SELECT payment_method,
    COUNT(*) AS total_orders
FROM orders_1
GROUP BY payment_method
ORDER BY total_orders DESC;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
    elif question ==  "7. What is the Revenue by payment method?":
        query = """SELECT payment_method,
    SUM(order_value) AS total_revenue
FROM orders_1
GROUP BY payment_method
ORDER BY total_revenue DESC;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
    elif question ==   "8. What is the average order value?":
        query = """SELECT
                         AVG(order_value) AS avg_order_value
FROM orders_1;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
    elif question ==  "9. what are the Top 5 days with highest revenue?":
        query = """SELECT order_date,
                   SUM(order_value) AS total_revenue
FROM orders_1
GROUP BY order_date
ORDER BY total_revenue DESC
LIMIT 5;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)
    elif question ==  "10. How many orders used discounts vs not?":
        query = """SELECT discount_used,
                          COUNT(*) AS total_orders
FROM orders_1
GROUP BY discount_used;"""
        result = pd.read_sql(query, conn)
        st.dataframe(result)