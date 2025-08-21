# backend.py

import psycopg2
from datetime import datetime
import pandas as pd

# Database connection function
def get_db_connection():
    """Establishes and returns a new database connection."""
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="marketing_db",
            user="postgres",
            password="your_password"
        )
        return conn
    except psycopg2.OperationalError as e:
        print(f"Error connecting to database: {e}")
        return None

# --- CRUD Operations ---

# CREATE
def create_campaign(name, budget, start_date, end_date, description, channels):
    """Inserts a new campaign and its channels into the database."""
    conn = get_db_connection()
    if conn is None:
        return False
    
    try:
        with conn.cursor() as cur:
            # Insert new campaign
            cur.execute(
                """
                INSERT INTO campaigns (name, budget, start_date, end_date, description)
                VALUES (%s, %s, %s, %s, %s) RETURNING id;
                """,
                (name, budget, start_date, end_date, description)
            )
            campaign_id = cur.fetchone()[0]
            
            # Insert channels for the new campaign
            for channel_id in channels:
                cur.execute(
                    """
                    INSERT INTO campaign_channels (campaign_id, channel_id)
                    VALUES (%s, %s);
                    """,
                    (campaign_id, channel_id)
                )
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error creating campaign: {e}")
        return False
    finally:
        conn.close()

def create_customer(name, email, region, demographics, last_purchase_date=None):
    """Inserts a new customer into the database."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO customers (name, email, region, demographics, last_purchase_date)
                VALUES (%s, %s, %s, %s, %s);
                """,
                (name, email, region, demographics, last_purchase_date)
            )
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error creating customer: {e}")
        return False
    finally:
        conn.close()

# READ
def get_all_campaigns():
    """Fetches all campaigns from the database."""
    conn = get_db_connection()
    if conn is None:
        return []
        
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("SELECT * FROM campaigns ORDER BY start_date DESC;")
            return cur.fetchall()
    except Exception as e:
        print(f"Error fetching campaigns: {e}")
        return []
    finally:
        conn.close()

def get_all_customers():
    """Fetches all customers from the database."""
    conn = get_db_connection()
    if conn is None:
        return []

    try:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("SELECT * FROM customers ORDER BY name;")
            return cur.fetchall()
    except Exception as e:
        print(f"Error fetching customers: {e}")
        return []
    finally:
        conn.close()

def get_all_channels():
    """Fetches all marketing channels from the database."""
    conn = get_db_connection()
    if conn is None:
        return []

    try:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("SELECT * FROM marketing_channels ORDER BY id;")
            return cur.fetchall()
    except Exception as e:
        print(f"Error fetching channels: {e}")
        return []
    finally:
        conn.close()

def get_campaign_channels(campaign_id):
    """Fetches channels for a specific campaign."""
    conn = get_db_connection()
    if conn is None:
        return []
        
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT mc.id, mc.channel_name
                FROM campaign_channels cc
                JOIN marketing_channels mc ON cc.channel_id = mc.id
                WHERE cc.campaign_id = %s;
                """,
                (campaign_id,)
            )
            return cur.fetchall()
    except Exception as e:
        print(f"Error fetching campaign channels: {e}")
        return []
    finally:
        conn.close()

# UPDATE
def update_campaign(campaign_id, name, budget, start_date, end_date, description):
    """Updates an existing campaign's details."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE campaigns
                SET name = %s, budget = %s, start_date = %s, end_date = %s, description = %s
                WHERE id = %s;
                """,
                (name, budget, start_date, end_date, description, campaign_id)
            )
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error updating campaign: {e}")
        return False
    finally:
        conn.close()

def update_customer(customer_id, name, email, region, demographics):
    """Updates an existing customer's details."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE customers
                SET name = %s, email = %s, region = %s, demographics = %s
                WHERE id = %s;
                """,
                (name, email, region, demographics, customer_id)
            )
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error updating customer: {e}")
        return False
    finally:
        conn.close()

# DELETE
def delete_campaign(campaign_id):
    """Deletes a campaign and its associated channels and metrics."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            # Delete associated records first
            cur.execute("DELETE FROM campaign_channels WHERE campaign_id = %s;", (campaign_id,))
            cur.execute("DELETE FROM performance_metrics WHERE campaign_id = %s;", (campaign_id,))
            cur.execute("DELETE FROM campaigns WHERE id = %s;", (campaign_id,))
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error deleting campaign: {e}")
        return False
    finally:
        conn.close()

def delete_customer(customer_id):
    """Deletes a customer from the database."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM customers WHERE id = %s;", (customer_id,))
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error deleting customer: {e}")
        return False
    finally:
        conn.close()

# --- Business Insights ---

def get_campaign_insights():
    """
    Provides key insights on campaign performance using aggregate functions.
    This function combines data from campaigns and performance metrics.
    """
    conn = get_db_connection()
    if conn is None:
        return pd.DataFrame()

    try:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("""
                SELECT
                    c.name,
                    c.budget,
                    mc.channel_name,
                    SUM(pm.emails_sent) as total_emails_sent,
                    SUM(pm.emails_opened) as total_emails_opened,
                    SUM(pm.emails_clicked) as total_emails_clicked,
                    (SUM(pm.emails_opened) * 100.0 / NULLIF(SUM(pm.emails_sent), 0)) AS open_rate,
                    (SUM(pm.emails_clicked) * 100.0 / NULLIF(SUM(pm.emails_opened), 0)) AS click_rate
                FROM campaigns c
                LEFT JOIN performance_metrics pm ON c.id = pm.campaign_id
                LEFT JOIN marketing_channels mc ON pm.channel_id = mc.id
                GROUP BY c.name, c.budget, mc.channel_name
                ORDER BY total_emails_sent DESC;
            """)
            results = cur.fetchall()
            df = pd.DataFrame(results)
            return df
    except Exception as e:
        print(f"Error getting insights: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def get_customer_insights():
    """Provides customer insights using aggregate functions."""
    conn = get_db_connection()
    if conn is None:
        return pd.DataFrame()
        
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("""
                SELECT
                    region,
                    COUNT(*) AS total_customers,
                    AVG(EXTRACT(YEAR FROM AGE(NOW(), last_purchase_date))) AS avg_years_since_last_purchase,
                    MAX(last_purchase_date) AS most_recent_purchase,
                    MIN(last_purchase_date) AS oldest_purchase
                FROM customers
                GROUP BY region
                ORDER BY total_customers DESC;
            """)
            results = cur.fetchall()
            df = pd.DataFrame(results)
            return df
    except Exception as e:
        print(f"Error getting customer insights: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def record_performance_data(campaign_id, channel_id, date, emails_sent, emails_opened, emails_clicked):
    """Records performance metrics for a campaign on a specific channel and date."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO performance_metrics (campaign_id, channel_id, metric_date, emails_sent, emails_opened, emails_clicked)
                VALUES (%s, %s, %s, %s, %s, %s);
                """,
                (campaign_id, channel_id, date, emails_sent, emails_opened, emails_clicked)
            )
            conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error recording performance data: {e}")
        return False
    finally:
        conn.close()