import os
import smtplib
import shutil
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from config import config
from logger import logger

def build_html_body(kpis: dict, analysis: dict) -> str:
    """
    Builds a professional HTML email body with styled tables and KPI metrics.
    """
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Generate Category Performance rows for HTML table
    cat_df = analysis['category_perf'].groupby('category').agg({
        'Revenue': 'sum',
        'Profit': 'sum',
        'UnitsSold': 'sum'
    }).reset_index().sort_values(by='Revenue', ascending=False)
    
    cat_rows_html = ""
    for idx, row in cat_df.iterrows():
        margin = (row['Profit'] / row['Revenue']) * 100 if row['Revenue'] > 0 else 0
        cat_rows_html += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #E2E8F0; text-align: left; font-weight: bold; color: #1B365D;">{row['category']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #E2E8F0; text-align: right;">${row['Revenue']:,.2f}</td>
            <td style="padding: 10px; border-bottom: 1px solid #E2E8F0; text-align: right; color: {'#00A896' if row['Profit'] >= 0 else '#E53E3E'};">${row['Profit']:,.2f}</td>
            <td style="padding: 10px; border-bottom: 1px solid #E2E8F0; text-align: right;">{margin:.1f}%</td>
            <td style="padding: 10px; border-bottom: 1px solid #E2E8F0; text-align: right;">{int(row['UnitsSold']):,}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #F8FAFC;
                color: #1E293B;
                margin: 0;
                padding: 0;
            }}
            .container {{
                max-width: 650px;
                margin: 30px auto;
                background-color: #FFFFFF;
                border-radius: 8px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                overflow: hidden;
                border: 1px solid #E2E8F0;
            }}
            .header {{
                background-color: #1B365D;
                padding: 30px 20px;
                text-align: center;
                color: #FFFFFF;
            }}
            .header h1 {{
                margin: 0;
                font-size: 24px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }}
            .header p {{
                margin: 5px 0 0 0;
                font-size: 14px;
                opacity: 0.8;
            }}
            .content {{
                padding: 30px 25px;
            }}
            .intro {{
                font-size: 15px;
                line-height: 1.6;
                color: #475569;
                margin-bottom: 25px;
            }}
            .kpi-grid {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 30px;
            }}
            .kpi-card {{
                background-color: #F1F5F9;
                border: 1px solid #E2E8F0;
                padding: 15px;
                border-radius: 6px;
                text-align: center;
            }}
            .kpi-title {{
                font-size: 11px;
                font-weight: bold;
                color: #64748B;
                text-transform: uppercase;
                margin-bottom: 5px;
            }}
            .kpi-val {{
                font-size: 20px;
                font-weight: bold;
                color: #1B365D;
            }}
            .table-title {{
                font-size: 16px;
                font-weight: bold;
                color: #1B365D;
                margin: 20px 0 10px 0;
                border-bottom: 2px solid #1B365D;
                padding-bottom: 5px;
            }}
            .data-table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 30px;
                font-size: 14px;
            }}
            .data-table th {{
                background-color: #5C768D;
                color: #FFFFFF;
                text-align: left;
                padding: 10px;
                font-weight: bold;
            }}
            .footer {{
                background-color: #F1F5F9;
                padding: 20px;
                text-align: center;
                font-size: 12px;
                color: #64748B;
                border-top: 1px solid #E2E8F0;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Executive Sales Performance Report</h1>
                <p>Automated Data Delivery Service | {timestamp_str}</p>
            </div>
            <div class="content">
                <p class="intro">
                    Dear Team,<br><br>
                    Please find attached the automated, comprehensive <b>Executive Sales Report</b> containing raw transaction logs, cleaned details, KPI dashboards, product category analytics, and state-wise performance breakdowns.
                    Below is an executive summary of key performance indicators:
                </p>
                
                <!-- KPI Dashboard Cards -->
                <table class="kpi-grid" cellpadding="10">
                    <tr>
                        <td width="50%">
                            <div class="kpi-card">
                                <div class="kpi-title">Total Revenue</div>
                                <div class="kpi-val">${kpis['total_revenue']:,.2f}</div>
                            </div>
                        </td>
                        <td width="50%">
                            <div class="kpi-card">
                                <div class="kpi-title">Total Profit</div>
                                <div class="kpi-val" style="color: #00A896;">${kpis['total_profit']:,.2f}</div>
                            </div>
                        </td>
                    </tr>
                    <tr>
                        <td>
                            <div class="kpi-card">
                                <div class="kpi-title">Profit Margin</div>
                                <div class="kpi-val">{kpis['profit_margin'] * 100:.1f}%</div>
                            </div>
                        </td>
                        <td>
                            <div class="kpi-card">
                                <div class="kpi-title">Average Order Value</div>
                                <div class="kpi-val">${kpis['aov']:,.2f}</div>
                            </div>
                        </td>
                    </tr>
                    <tr>
                        <td>
                            <div class="kpi-card">
                                <div class="kpi-title">Total Orders</div>
                                <div class="kpi-val">{kpis['total_orders']:,}</div>
                            </div>
                        </td>
                        <td>
                            <div class="kpi-card">
                                <div class="kpi-title">Total Units Sold</div>
                                <div class="kpi-val">{kpis['total_quantity']:,}</div>
                            </div>
                        </td>
                    </tr>
                </table>
                
                <div class="table-title">Performance by Product Category</div>
                <table class="data-table">
                    <thead>
                        <tr>
                            <th style="text-align: left;">Category</th>
                            <th style="text-align: right;">Revenue</th>
                            <th style="text-align: right;">Profit</th>
                            <th style="text-align: right;">Margin</th>
                            <th style="text-align: right;">Units Sold</th>
                        </tr>
                    </thead>
                    <tbody>
                        {cat_rows_html}
                    </tbody>
                </table>
                
                <p class="intro" style="margin-top: 20px;">
                    Please open the attached Excel spreadsheet to access raw sheets, individual tables, customer segments, product lists, and dynamic conditional formatted matrices.
                </p>
            </div>
            <div class="footer">
                <p>This is an automated report generated by the SQL Analytics Pipeline. Please do not reply directly to this email.</p>
                <p>&copy; {datetime.now().year} Data Analytics Automation Engine.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html

def send_mock_email(html_body: str, attachment_path: str):
    """
    Writes mock email outputs to local reports/ directory.
    """
    logger.info("EMAIL_MOCK is set to True. Simulating email transmission...")
    
    mock_body_path = os.path.join(config.REPORTS_DIR, "mock_email_body.html")
    mock_attach_path = os.path.join(config.REPORTS_DIR, f"mock_attached_{os.path.basename(attachment_path)}")
    
    # Save HTML Body
    try:
        with open(mock_body_path, 'w', encoding='utf-8') as f:
            f.write(html_body)
        logger.info(f"Mock email HTML body saved at: {mock_body_path}")
    except Exception as e:
        logger.error(f"Failed to save mock email body: {e}")
        
    # Copy attachment
    try:
        shutil.copy2(attachment_path, mock_attach_path)
        logger.info(f"Mock attachment copied at: {mock_attach_path}")
    except Exception as e:
        logger.error(f"Failed to copy mock email attachment: {e}")
        
    logger.info("Mock email sending process finished successfully.")

def send_real_email(html_body: str, attachment_path: str):
    """
    Sends email via real SMTP connection.
    """
    logger.info(f"Preparing SMTP email transmission to recipients: {config.EMAIL_RECIPIENTS}...")
    
    if not config.SMTP_USER or not config.SMTP_PASSWORD:
        logger.error("SMTP credentials are missing in configuration. Email aborting.")
        raise ValueError("Missing SMTP_USER or SMTP_PASSWORD environment variables.")
        
    # Setup MIME message
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Executive Sales Performance Report - {datetime.now().strftime('%Y-%m-%d')}"
    msg["From"] = config.SMTP_USER
    msg["To"] = ", ".join(config.EMAIL_RECIPIENTS)
    
    # Attach HTML
    msg.attach(MIMEText(html_body, "html"))
    
    # Attach file
    if os.path.exists(attachment_path):
        filename = os.path.basename(attachment_path)
        attachment = open(attachment_path, "rb")
        
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename= {filename}")
        msg.attach(part)
        attachment.close()
    else:
        logger.warning(f"Attachment file not found at {attachment_path}. Sending email without attachment.")

    # Send message via SMTP
    try:
        if config.SMTP_PORT == 465:
            # SSL Connection
            server = smtplib.SMTP_SSL(config.SMTP_SERVER, config.SMTP_PORT)
        else:
            # TLS Connection (usually port 587)
            server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
            server.starttls()
            
        server.login(config.SMTP_USER, config.SMTP_PASSWORD)
        server.sendmail(config.SMTP_USER, config.EMAIL_RECIPIENTS, msg.as_string())
        server.quit()
        logger.info("SMTP Email sent successfully to all recipients.")
    except Exception as e:
        logger.error(f"SMTP connection or authentication failed: {e}")
        raise

def send_report_email(kpis: dict, analysis: dict, attachment_path: str):
    """
    Builds the email body and directs the transmission based on mock settings.
    """
    html_body = build_html_body(kpis, analysis)
    
    if config.EMAIL_MOCK:
        send_mock_email(html_body, attachment_path)
    else:
        send_real_email(html_body, attachment_path)
