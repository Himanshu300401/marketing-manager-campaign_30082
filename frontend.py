# frontend.py

import streamlit as st
import pandas as pd
from datetime import datetime
import backend as db

# Streamlit App
st.set_page_config(layout="wide")

st.title("Marketing Campaign Manager")
st.markdown("---")

# Main Menu
menu = ["Campaigns", "Customers", "Performance", "Business Insights"]
choice = st.sidebar.selectbox("Navigation", menu)

# --- Campaign Management Section ---
if choice == "Campaigns":
    st.header("Campaign Management")
    st.subheader("Create a New Campaign")

    # Get channels for the dropdown
    channels_df = pd.DataFrame(db.get_all_channels())
    if not channels_df.empty:
        channels_df.columns = ["id", "channel_name"]
        channel_options = {row["channel_name"]: row["id"] for index, row in channels_df.iterrows()}
        
        with st.form("create_campaign_form", clear_on_submit=True):
            campaign_name = st.text_input("Campaign Name", placeholder="e.g., Summer Sale 2024")
            campaign_budget = st.number_input("Budget ($)", min_value=0.0, format="%.2f")
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", datetime.now())
            with col2:
                end_date = st.date_input("End Date", datetime.now())
            campaign_description = st.text_area("Description")
            selected_channels = st.multiselect("Marketing Channels", list(channel_options.keys()))
            
            submitted = st.form_submit_button("Create Campaign")
            if submitted:
                channel_ids = [channel_options[c] for c in selected_channels]
                if db.create_campaign(campaign_name, campaign_budget, start_date, end_date, campaign_description, channel_ids):
                    st.success("Campaign created successfully!")
                else:
                    st.error("Failed to create campaign. Check database connection and data.")
    else:
        st.warning("No marketing channels found. Please add them directly in your database before creating a campaign.")
    
    st.markdown("---")
    st.subheader("Active Campaigns")
    campaigns_data = db.get_all_campaigns()
    if campaigns_data:
        df_campaigns = pd.DataFrame(campaigns_data)
        st.dataframe(df_campaigns, use_container_width=True)

        st.subheader("Update/Delete Campaign")
        
        # CRUD: Update/Delete logic
        campaign_names = {c["name"]: c["id"] for c in campaigns_data}
        selected_campaign_name = st.selectbox("Select Campaign to Update/Delete", list(campaign_names.keys()))
        selected_campaign_id = campaign_names.get(selected_campaign_name)
        
        if selected_campaign_id:
            campaign_to_edit = next((c for c in campaigns_data if c["id"] == selected_campaign_id), None)
            
            if campaign_to_edit:
                with st.expander("Update Campaign Details"):
                    with st.form("update_campaign_form"):
                        new_name = st.text_input("New Name", value=campaign_to_edit["name"])
                        new_budget = st.number_input("New Budget ($)", value=float(campaign_to_edit["budget"]))
                        new_start_date = st.date_input("New Start Date", value=campaign_to_edit["start_date"])
                        new_end_date = st.date_input("New End Date", value=campaign_to_edit["end_date"])
                        new_description = st.text_area("New Description", value=campaign_to_edit["description"])
                        
                        update_submitted = st.form_submit_button("Update Campaign")
                        if update_submitted:
                            if db.update_campaign(selected_campaign_id, new_name, new_budget, new_start_date, new_end_date, new_description):
                                st.success("Campaign updated successfully!")
                            else:
                                st.error("Failed to update campaign.")
                
                if st.button("Delete Campaign"):
                    if db.delete_campaign(selected_campaign_id):
                        st.success("Campaign deleted successfully!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to delete campaign.")

# --- Customer Segmentation Section ---
elif choice == "Customers":
    st.header("Customer Segmentation")
    st.subheader("Add New Customer")
    with st.form("create_customer_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            customer_name = st.text_input("Customer Name")
            customer_email = st.text_input("Email", placeholder="e.g., user@example.com")
        with col2:
            customer_region = st.text_input("Region")
            last_purchase = st.date_input("Last Purchase Date (Optional)", value=None)
        customer_demographics = st.text_area("Demographics (e.g., Age, Gender, Interests)")
        
        submitted = st.form_submit_button("Add Customer")
        if submitted:
            if db.create_customer(customer_name, customer_email, customer_region, customer_demographics, last_purchase):
                st.success("Customer added successfully!")
            else:
                st.error("Failed to add customer. Check if the email is already in use.")

    st.markdown("---")
    st.subheader("Customer Database")
    customers_data = db.get_all_customers()
    if customers_data:
        df_customers = pd.DataFrame(customers_data)
        st.dataframe(df_customers, use_container_width=True)

        st.subheader("Update/Delete Customer")
        
        # CRUD: Update/Delete logic
        customer_emails = {c["email"]: c["id"] for c in customers_data}
        selected_customer_email = st.selectbox("Select Customer to Update/Delete by Email", list(customer_emails.keys()))
        selected_customer_id = customer_emails.get(selected_customer_email)

        if selected_customer_id:
            customer_to_edit = next((c for c in customers_data if c["id"] == selected_customer_id), None)
            
            if customer_to_edit:
                with st.expander("Update Customer Details"):
                    with st.form("update_customer_form"):
                        new_name = st.text_input("New Name", value=customer_to_edit["name"])
                        new_email = st.text_input("New Email", value=customer_to_edit["email"])
                        new_region = st.text_input("New Region", value=customer_to_edit["region"])
                        new_demographics = st.text_area("New Demographics", value=customer_to_edit["demographics"])
                        
                        update_submitted = st.form_submit_button("Update Customer")
                        if update_submitted:
                            if db.update_customer(selected_customer_id, new_name, new_email, new_region, new_demographics):
                                st.success("Customer updated successfully!")
                            else:
                                st.error("Failed to update customer.")

                if st.button("Delete Customer"):
                    if db.delete_customer(selected_customer_id):
                        st.success("Customer deleted successfully!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to delete customer.")

# --- Performance Tracking Section ---
elif choice == "Performance":
    st.header("Performance Tracking")
    st.subheader("Record Campaign Performance")

    campaigns_data = db.get_all_campaigns()
    channels_data = db.get_all_channels()

    if campaigns_data and channels_data:
        campaign_options = {c["name"]: c["id"] for c in campaigns_data}
        channel_options = {ch["channel_name"]: ch["id"] for ch in channels_data}

        with st.form("record_performance_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                campaign_name = st.selectbox("Select Campaign", list(campaign_options.keys()))
                channel_name = st.selectbox("Select Channel", list(channel_options.keys()))
                metric_date = st.date_input("Date")
            with col2:
                emails_sent = st.number_input("Emails Sent", min_value=0, step=1)
                emails_opened = st.number_input("Emails Opened", min_value=0, step=1)
                emails_clicked = st.number_input("Emails Clicked", min_value=0, step=1)

            submitted = st.form_submit_button("Record Data")
            if submitted:
                campaign_id = campaign_options[campaign_name]
                channel_id = channel_options[channel_name]
                if emails_opened > emails_sent or emails_clicked > emails_opened:
                    st.error("Emails opened cannot be more than emails sent, and emails clicked cannot be more than emails opened.")
                else:
                    if db.record_performance_data(campaign_id, channel_id, metric_date, emails_sent, emails_opened, emails_clicked):
                        st.success("Performance data recorded successfully!")
                    else:
                        st.error("Failed to record performance data.")
    else:
        st.warning("Please create at least one campaign and one channel to record performance data.")

# --- Business Insights Section ---
elif choice == "Business Insights":
    st.header("Business Insights")
    st.markdown("Get a quick overview of your campaigns and customer base.")
    
    st.subheader("Campaign Performance Summary")
    
    campaign_insights_df = db.get_campaign_insights()
    if not campaign_insights_df.empty:
        st.dataframe(campaign_insights_df.set_index("name"), use_container_width=True)
    else:
        st.info("No campaign performance data available yet.")
        
    st.markdown("---")
    st.subheader("Customer Demographics Insights")
    
    customer_insights_df = db.get_customer_insights()
    if not customer_insights_df.empty:
        st.dataframe(customer_insights_df.set_index("region"), use_container_width=True)
    else:
        st.info("No customer data available yet.")