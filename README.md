# Automated SQL Data Reporting and Email System

An enterprise-grade, end-to-end Data Analytics Automation System built in Python. The system automatically connects to a SQL database (MySQL with automatic local SQLite failover), extracts multi-table sales data, cleans and enriches it using Pandas, conducts business performance analysis, plots high-resolution analytical charts, compiles a professional multi-sheet corporate-styled Excel workbook, and delivers the report to multiple stakeholders via SMTP HTML email (with attachment).

This project is built to showcase production-ready data engineering and automation capabilities for top-tier consulting firms (such as Deloitte, EY, PwC, Accenture) and financial institutions (like JPMorgan Chase).

---

## Key Features

- **Robust SQL Connection Pool**: Utilizes SQLAlchemy with a connection pool, automatic keep-alive pinging, and connection error handling.
- **Zero-Config Evaluation (Dual Dialect Failover)**: Attempts to connect to MySQL; on failure, it automatically fails over to a local SQLite database, generating and seeding it on the fly so the pipeline is fully runnable out-of-the-box.
- **Massive Realistic Dataset**: Seeds the database with over 12,000 transaction records across multiple normalized tables (Customers, Products, Orders, Sales) representing realistic sales curves, regions, and products.
- **ETL Transformation & Analytics Layer**: Implements Pandas logic for deduplication, null imputation, type parsing, and text formatting. Calculates vital KPIs (Revenue, Profit, Margins, Average Order Value, Monthly Trends, Segment Performance).
- **Executive Charts**: Plots styled, publication-quality Matplotlib figures (no default styles) representing revenue trends, category performance, regional sales share, and top products.
- **Premium Corporate Excel Styling**: Generates a multi-sheet OpenPyXL workbook utilizing a "Classic Navy & Slate" theme, featuring auto-adjusted column widths, currency formats, freeze panes, auto-filters, and conditional formatting on profit margins.
- **Responsive HTML SMTP Email**: Dynamically generates a responsive HTML email summarizing top KPIs and category breakdowns in structured tables, attaching the Excel report. Supports multiple recipients and a sandboxed `EMAIL_MOCK` mode for local validation.
- **Centralized Logging & Scheduling**: Implements dual-target logging (stdout + file) and allows scheduling using the `schedule` library to execute the pipeline daily at 9:00 AM.

---

## Project Structure

```
automation_project/
│
├── config.py             # Configuration loader (.env parser)
├── logger.py             # Centralized dual-target logging (Console & File)
├── database.py           # SQL connection and schema execution (with SQLite fallback)
├── extract.py            # Extraction queries from SQL to Pandas DataFrames
├── transform.py          # Data cleaning, normalization, and calculated fields
├── analysis.py           # Business analysis and KPI calculators
├── charts.py             # Publication-quality Matplotlib chart generator
├── report.py             # Excel creation, multi-sheet compiler, and styling
├── email_sender.py       # SMTP MIME multi-recipient email delivery (with mock mode)
├── scheduler.py          # Pipeline daily 9:00 AM automation trigger
├── main.py               # Central CLI orchestrator and entry point
│
├── requirements.txt      # Project library dependencies
├── README.md             # Project documentation (this file)
├── .env                  # Environment configurations (Credentials & paths)
│
├── sql/
│   ├── create_database.sql   # Raw MySQL database and table schemas
│   └── insert_data.sql       # SQL statements to insert generated mock data
│
├── scripts/
│   └── generate_mock_data.py # Mock data generator (creates seed SQL file)
│
├── reports/              # Target folder for Excel reports and mock emails
├── logs/                 # Target folder for logging output files
└── screenshots/          # Folder for portfolio visualization images
```

---

## Workflow Architecture

```mermaid
flowchart TD
    A[main.py CLI / scheduler.py] --> B[database.py Engine Init]
    B -->|Try MySQL| C{{MySQL Server Online?}}
    C -->|Yes| D[Use MySQL Dialect]
    C -->|No| E[Failover: Use SQLite Dialect]
    
    B --> F[Seeding Phase: --seed]
    F -->|MySQL| G[Run create_database.sql & insert_data.sql]
    F -->|SQLite| H[Programmatic Seeding: Pandas to_sql]
    
    A --> I[ETL Pipeline Execution]
    I --> J[extract.py: SQL Queries to DataFrames]
    J --> K[transform.py: Pandas Data Cleaning & Joins]
    K --> L[analysis.py: Business KPIs & Trends]
    L --> M[charts.py: Matplotlib PNG Exports]
    M --> N[report.py: OpenPyXL Sheet Compiling & Styling]
    N --> O[email_sender.py: Form HTML Message & Attach Excel]
    
    O --> P{{EMAIL_MOCK Toggle?}}
    P -->|True| Q[Save mock_email_body.html and Excel to reports/]
    P -->|False| R[Deliver via SMTP to Recipients]
```

---

## Database Schema Model

The mock database represents a classic sales operation schema:
- **`customers`**: Stores profile information (id, name, email, city, state, postal code, segment).
- **`products`**: Contains product catalogs (id, name, category, sub-category, price, cost).
- **`orders`**: Orders tracking header (id, customer_id, order_date, ship_date, ship_mode).
- **`sales`**: Granular transaction line-items (id, order_id, product_id, qty, historical price/cost, discount).

---

## Environment Configuration

Configure the environment variables by editing the `.env` file in the root directory:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password
DB_NAME=sales_reporting

# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=sender@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_RECIPIENTS=recipient1@example.com,recipient2@example.com

# Pipeline Settings
# Set EMAIL_MOCK to True to save the HTML email and Excel attachment to the reports/ directory
# instead of connecting to a real SMTP server. Set to False for production SMTP delivery.
EMAIL_MOCK=True
```

---

## Installation & Setup

1. **Clone/Move to the workspace directory**:
   ```bash
   cd PythonAutomationPrj
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify the environment**:
   Review the `.env` file configurations. If you do not have a MySQL instance, the application will run in local SQLite fallback mode.

---

## How to Run

The orchestrator `main.py` provides a clean CLI interface.

### 1. Initialize and Seed the Database
Generate the mock data SQL script and seed the database (MySQL or SQLite fallback file):
```bash
python main.py --seed
```

### 2. Execute the ETL Pipeline Immediately
Run the full data analysis, generate charts, build the Excel report, and send/mock the email:
```bash
python main.py --run-now
```

### 3. Start the Scheduled Daemon
Run the background scheduler to trigger the pipeline automatically every morning at 09:00 AM:
```bash
python main.py --scheduler
```

### 4. Default Mode (Run-and-Schedule)
Running the script without arguments will verify the database connection (seeding SQLite automatically if missing), run the pipeline once to output immediate results, and then launch the scheduler listener:
```bash
python main.py
```

---

## Analytics & Excel Formatting Aesthetics

The compiled workbook (`reports/Executive_Sales_Report_YYYYMMDD.xlsx`) includes several worksheets styled according to modern dashboard guidelines:
- **`KPI Dashboard`**: Summarizes high-level metrics (Total Revenue, Total Profit, Margins, Average Order Value, Orders) using colored cards, large text fonts, and border panels.
- **`Visual Charts`**: Embeds the Matplotlib charts (Trend, Share, Category, Top Products) in structured columns.
- **`Sales Summary`**: Displays pivot grids of monthly sales trends and category values.
- **`Product Analysis` & `Customer Analysis`**: Detailed performance tables with columns like Revenue, Profit, Units, and Segment names.
- **`Cleaned Data`**: Shows the full transaction tables with:
  - Header Row styled with White text on Navy blue fill (`#1B365D`).
  - Active Data Auto-Filters and Frozen Header pane.
  - Formatted currencies (`$#,##0.00`) and percentages (`0.0%`).
  - Zebra striping (`#F1F5F9` on alternating rows).
  - Conditional Formatting (soft red background for negative profit transactions).

---

## Future Improvements

1. **Dockerization**: Containerize the python pipeline and the MySQL server using `docker-compose` for rapid deployment.
2. **Cloud Migration**: Deploy the execution script to an AWS Lambda function triggered by an Amazon EventBridge cron rule, saving reports to an S3 bucket and sending emails via Amazon SES.
3. **Data Quality Tests**: Incorporate a validation layer using `Great Expectations` or `pydantic` to reject anomalous source data before ETL processing.
4. **Slack/Teams Integration**: Integrate a webhook client to post KPI summaries and performance card screenshots directly to corporate chat channels.
5. **Interactive Dashboard**: Build a Streamlit dashboard that connects to the database to let executives filter and query data dynamically.
