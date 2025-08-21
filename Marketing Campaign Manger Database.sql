-- Create the campaigns table to manage marketing campaigns
CREATE TABLE campaigns (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    budget DECIMAL(10, 2),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    description TEXT
);

-- Create the customers table for customer segmentation
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    region VARCHAR(255),
    demographics TEXT,
    last_purchase_date DATE
);

-- Create a table for marketing channels
CREATE TABLE marketing_channels (
    id SERIAL PRIMARY KEY,
    channel_name VARCHAR(100) UNIQUE NOT NULL
);

-- Create a junction table to link campaigns with channels
CREATE TABLE campaign_channels (
    campaign_id INTEGER REFERENCES campaigns(id),
    channel_id INTEGER REFERENCES marketing_channels(id),
    PRIMARY KEY (campaign_id, channel_id)
);

-- Create a table to track performance metrics for each campaign and channel
CREATE TABLE performance_metrics (
    id SERIAL PRIMARY KEY,
    campaign_id INTEGER REFERENCES campaigns(id),
    channel_id INTEGER REFERENCES marketing_channels(id),
    metric_date DATE NOT NULL,
    emails_sent INTEGER DEFAULT 0,
    emails_opened INTEGER DEFAULT 0,
    emails_clicked INTEGER DEFAULT 0
);