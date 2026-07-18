import os
import openpyxl
import pandas as pd
from datetime import datetime
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule
from openpyxl.drawing.image import Image as OpenpyxlImage
from config import config
from logger import logger

# Styling Constants (Navy & Slate Theme)
FONT_NAME = "Segoe UI"
COLOR_NAVY = "1B365D"
COLOR_SLATE = "5C768D"
COLOR_TEAL = "00A896"
COLOR_LIGHT_BG = "F8FAFC"
COLOR_ZEBRA = "F1F5F9"
COLOR_BORDER = "CBD5E1"
COLOR_WHITE = "FFFFFF"

# Fonts
font_title = Font(name=FONT_NAME, size=16, bold=True, color=COLOR_NAVY)
font_subtitle = Font(name=FONT_NAME, size=11, italic=True, color=COLOR_SLATE)
font_header = Font(name=FONT_NAME, size=11, bold=True, color=COLOR_WHITE)
font_data = Font(name=FONT_NAME, size=11, color="000000")
font_kpi_label = Font(name=FONT_NAME, size=10, bold=True, color=COLOR_SLATE)
font_kpi_value = Font(name=FONT_NAME, size=18, bold=True, color=COLOR_NAVY)

# Fills
fill_header = PatternFill(start_color=COLOR_NAVY, end_color=COLOR_NAVY, fill_type="solid")
fill_zebra = PatternFill(start_color=COLOR_ZEBRA, end_color=COLOR_ZEBRA, fill_type="solid")
fill_kpi_header = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
fill_total_row = PatternFill(start_color="E6F4F1", end_color="E6F4F1", fill_type="solid")

# Borders
thin_side = Side(border_style="thin", color=COLOR_BORDER)
border_thin = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
border_double_bottom = Border(top=thin_side, bottom=Side(border_style="double", color=COLOR_NAVY))

# Alignments
align_center = Alignment(horizontal="center", vertical="center")
align_left = Alignment(horizontal="left", vertical="center")
align_right = Alignment(horizontal="right", vertical="center")
align_wrap = Alignment(horizontal="center", vertical="center", wrap_text=True)

# Number Formats
FMT_CURRENCY = "$#,##0.00"
FMT_PERCENT = "0.0%"
FMT_INTEGER = "#,##0"
FMT_DATE = "YYYY-MM-DD"

def style_data_grid(ws, start_row, start_col, end_row, end_col, alignments=None, formats=None):
    """
    Applies consistent borders, fonts, and backgrounds to a range of cells.
    """
    for r in range(start_row, end_row + 1):
        is_even = (r - start_row) % 2 == 1
        for c in range(start_col, end_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = font_data
            cell.border = border_thin
            
            # Apply zebra striping
            if is_even:
                cell.fill = fill_zebra
                
            # Apply column alignments
            if alignments and c in alignments:
                cell.alignment = alignments[c]
                
            # Apply formats
            if formats and c in formats:
                cell.number_format = formats[c]

def auto_fit_columns(ws, max_padding=3, min_width=10):
    """
    Adjusts worksheet columns to fit their content widths.
    """
    ws.views.sheetView[0].showGridLines = True  # Ensure grid lines are visible
    for col in ws.columns:
        max_len = 0
        for cell in col:
            # Avoid long strings in calculations (like formulas or charts)
            if cell.value and not str(cell.value).startswith("="):
                max_len = max(max_len, len(str(cell.value)))
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + max_padding, min_width)

def build_kpi_dashboard_sheet(wb, kpis):
    """Creates the KPI Dashboard cover sheet."""
    ws = wb.create_sheet(title="KPI Dashboard", index=0)
    ws.views.sheetView[0].showGridLines = True
    
    # Title
    ws["B2"] = "Automated Sales Reporting & KPI Dashboard"
    ws["B2"].font = font_title
    ws["B3"] = f"Report Generated On: {config.EMAIL_RECIPIENTS[0] if config.EMAIL_RECIPIENTS else ''} | Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws["B3"].font = font_subtitle
    
    # Define KPI card specifications (TopLeftCell, Label, Value, Format)
    cards = [
        ("B5", "TOTAL REVENUE", kpis['total_revenue'], FMT_CURRENCY),
        ("E5", "TOTAL COST", kpis['total_cost'], FMT_CURRENCY),
        ("B8", "TOTAL PROFIT", kpis['total_profit'], FMT_CURRENCY),
        ("E8", "PROFIT MARGIN", kpis['profit_margin'], FMT_PERCENT),
        ("B11", "AVERAGE ORDER VALUE", kpis['aov'], FMT_CURRENCY),
        ("E11", "TOTAL ORDERS", kpis['total_orders'], FMT_INTEGER)
    ]
    
    # Helper to construct a card
    for start_cell, label, val, num_format in cards:
        start_row = int(start_cell[1:])
        start_col = openpyxl.utils.column_index_from_string(start_cell[0])
        
        # Merge cell blocks for cards
        ws.merge_cells(start_row=start_row, start_column=start_col, end_row=start_row, end_column=start_col+2)
        ws.merge_cells(start_row=start_row+1, start_column=start_col, end_row=start_row+2, end_column=start_col+2)
        
        # Style header cell of the card
        lbl_cell = ws.cell(row=start_row, column=start_col, value=label)
        lbl_cell.font = font_kpi_label
        lbl_cell.alignment = align_center
        lbl_cell.fill = fill_kpi_header
        
        # Style value cell of the card
        val_cell = ws.cell(row=start_row+1, column=start_col, value=val)
        val_cell.font = font_kpi_value
        val_cell.alignment = align_center
        val_cell.number_format = num_format
        
        # Apply borders to the card block
        for r in range(start_row, start_row+3):
            for c in range(start_col, start_col+3):
                ws.cell(row=r, column=c).border = border_thin
                
    # Format layout widths
    ws.column_dimensions["A"].width = 3
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 12
    ws.column_dimensions["G"].width = 12

def build_charts_sheet(wb, chart_paths):
    """Creates a sheet and embeds the Matplotlib chart images."""
    ws = wb.create_sheet(title="Visual Charts", index=1)
    ws.views.sheetView[0].showGridLines = True
    
    ws["B2"] = "Executive Sales Visualizations"
    ws["B2"].font = font_title
    ws["B3"] = "Interactive analytical charts representing business trends, product categories, and regional sales."
    ws["B3"].font = font_subtitle
    
    # We will embed charts in a nice grid:
    # Top Row: Monthly Trend (B5), Regional Share (I5)
    # Bottom Row: Category Performance (B28), Top Products (I28)
    
    embeddings = [
        ("monthly_trend", "B5"),
        ("regional_sales", "I5"),
        ("category_perf", "B27"),
        ("top_products", "I27")
    ]
    
    for key, cell in embeddings:
        if key in chart_paths and os.path.exists(chart_paths[key]):
            try:
                img = OpenpyxlImage(chart_paths[key])
                ws.add_image(img, cell)
                logger.info(f"Embedded chart {key} at cell {cell}.")
            except Exception as e:
                logger.error(f"Failed to embed chart {key}: {e}")
                
    # Column width adjustments to make sure grid spaces fit nicely
    ws.column_dimensions["A"].width = 3
    ws.column_dimensions["H"].width = 4
    
def write_dataframe_to_sheet(ws, df, start_row, start_col, headers=None, alignments=None, formats=None, freeze_headers=True):
    """
    Utility method that writes a Pandas DataFrame into a sheet and applies professional grid styling.
    """
    # 1. Write Header Row
    cols = headers if headers else df.columns.tolist()
    for col_idx, header_text in enumerate(cols, start=start_col):
        cell = ws.cell(row=start_row, column=col_idx, value=header_text)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = border_thin
        
    # Enable AutoFilter on header row
    # Adjust range later
    
    # 2. Write Data Rows
    data_values = df.values.tolist()
    for row_offset, row_data in enumerate(data_values, start=start_row+1):
        for col_offset, cell_val in enumerate(row_data, start=start_col):
            # Convert NaN to empty string
            if pd.isna(cell_val):
                cell_val = ""
            cell = ws.cell(row=row_offset, column=col_offset, value=cell_val)
            
    # 3. Apply grid styling
    end_row = start_row + len(df)
    end_col = start_col + len(cols) - 1
    style_data_grid(ws, start_row+1, start_col, end_row, end_col, alignments, formats)
    
    # Apply freeze panes
    if freeze_headers:
        ws.freeze_panes = ws.cell(row=start_row+1, column=start_col)
        
    # Enable filters
    ws.auto_filter.ref = f"{get_column_letter(start_col)}{start_row}:{get_column_letter(end_col)}{end_row}"
    
    return end_row

def build_sales_summary_sheet(wb, analysis):
    """Creates the Sales Summary sheet with Monthly Trends and Category Performance."""
    ws = wb.create_sheet(title="Sales Summary")
    
    # 1. Monthly Trend Table
    ws["B2"] = "Monthly Performance Trend"
    ws["B2"].font = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_NAVY)
    
    monthly_df = analysis['monthly_trend']
    aligns_m = {2: align_center, 3: align_center, 4: align_right, 5: align_right, 6: align_right, 7: align_center, 8: align_right}
    formats_m = {4: FMT_CURRENCY, 5: FMT_CURRENCY, 6: FMT_CURRENCY, 7: FMT_INTEGER, 8: FMT_INTEGER}
    
    end_m = write_dataframe_to_sheet(
        ws, monthly_df, start_row=4, start_col=2,
        headers=["Year", "Month", "Revenue", "Cost", "Profit", "Orders Count", "Units Sold"],
        alignments=aligns_m, formats=formats_m, freeze_headers=False
    )
    
    # 2. Product Category Performance Table
    ws["B" + str(end_m + 3)] = "Product Category Performance"
    ws["B" + str(end_m + 3)].font = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_NAVY)
    
    cat_df = analysis['category_perf']
    aligns_c = {2: align_left, 3: align_left, 4: align_right, 5: align_right, 6: align_right, 7: align_right, 8: align_right}
    formats_c = {4: FMT_CURRENCY, 5: FMT_CURRENCY, 6: FMT_CURRENCY, 7: FMT_INTEGER, 8: FMT_PERCENT}
    
    write_dataframe_to_sheet(
        ws, cat_df, start_row=end_m+5, start_col=2,
        headers=["Category", "Sub-Category", "Revenue", "Cost", "Profit", "Units Sold", "Margin"],
        alignments=aligns_c, formats=formats_c, freeze_headers=False
    )
    
    auto_fit_columns(ws)

def build_product_analysis_sheet(wb, analysis):
    """Creates the Product Analysis sheet."""
    ws = wb.create_sheet(title="Product Analysis")
    
    # 1. Top 10 Products
    ws["B2"] = "Top 10 Products by Revenue"
    ws["B2"].font = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_NAVY)
    
    top_p = analysis['top_10_products']
    aligns_p = {2: align_left, 3: align_left, 4: align_right, 5: align_right, 6: align_right}
    formats_p = {4: FMT_CURRENCY, 5: FMT_CURRENCY, 6: FMT_INTEGER}
    
    end_p = write_dataframe_to_sheet(
        ws, top_p, start_row=4, start_col=2,
        headers=["Product Name", "Category", "Revenue", "Profit", "Units Sold"],
        alignments=aligns_p, formats=formats_p, freeze_headers=False
    )
    
    # 2. Best Sellers vs Worst Sellers Side-by-Side
    ws["B" + str(end_p + 3)] = "Top Selling Products (by Volume)"
    ws["B" + str(end_p + 3)].font = Font(name=FONT_NAME, size=12, bold=True, color=COLOR_NAVY)
    
    best_df = analysis['best_selling_products']
    end_best = write_dataframe_to_sheet(
        ws, best_df, start_row=end_p+5, start_col=2,
        headers=["Product Name", "Category", "Revenue", "Profit", "Units Sold"],
        alignments=aligns_p, formats=formats_p, freeze_headers=False
    )
    
    ws["I" + str(end_p + 3)] = "Slowest Selling Products (by Volume)"
    ws["I" + str(end_p + 3)].font = Font(name=FONT_NAME, size=12, bold=True, color=COLOR_NAVY)
    
    worst_df = analysis['worst_selling_products']
    write_dataframe_to_sheet(
        ws, worst_df, start_row=end_p+5, start_col=9,
        headers=["Product Name", "Category", "Revenue", "Profit", "Units Sold"],
        alignments=aligns_p, formats=formats_p, freeze_headers=False
    )
    
    auto_fit_columns(ws)

def build_customer_analysis_sheet(wb, analysis):
    """Creates the Customer Analysis sheet."""
    ws = wb.create_sheet(title="Customer Analysis")
    
    # 1. Top Customers
    ws["B2"] = "Top 10 Customers by Revenue"
    ws["B2"].font = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_NAVY)
    
    top_c = analysis['top_10_customers']
    aligns_c = {2: align_left, 3: align_left, 4: align_left, 5: align_left, 6: align_right, 7: align_right, 8: align_right, 9: align_right}
    formats_c = {6: FMT_CURRENCY, 7: FMT_CURRENCY, 8: FMT_INTEGER, 9: FMT_INTEGER}
    
    end_c = write_dataframe_to_sheet(
        ws, top_c, start_row=4, start_col=2,
        headers=["Customer Name", "Segment", "City", "State", "Revenue", "Profit", "Orders", "Units Purchased"],
        alignments=aligns_c, formats=formats_c, freeze_headers=False
    )
    
    # 2. Segment Performance
    ws["B" + str(end_c + 3)] = "Performance by Customer Segment"
    ws["B" + str(end_c + 3)].font = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_NAVY)
    
    seg_df = analysis['segment_perf']
    aligns_s = {2: align_left, 3: align_right, 4: align_right, 5: align_right, 6: align_right, 7: align_right}
    formats_s = {3: FMT_CURRENCY, 4: FMT_CURRENCY, 5: FMT_INTEGER, 6: FMT_INTEGER, 7: FMT_PERCENT}
    
    write_dataframe_to_sheet(
        ws, seg_df, start_row=end_c+5, start_col=2,
        headers=["SegmentName", "Revenue", "Profit", "Orders", "Units Purchased", "Margin"],
        alignments=aligns_s, formats=formats_s, freeze_headers=False
    )
    
    auto_fit_columns(ws)

def build_cleaned_data_sheet(wb, enriched_df):
    """Creates sheet containing full cleaned and enriched transactions dataset."""
    ws = wb.create_sheet(title="Cleaned Data")
    
    # Select columns to display in cleaned data sheet
    cols_to_keep = [
        'sales_id', 'order_id', 'order_date', 'ship_date', 'ship_mode',
        'CustomerName', 'email', 'segment', 'city', 'state',
        'product_name', 'category', 'sub_category',
        'quantity', 'unit_price', 'discount', 'Revenue', 'Cost', 'Profit'
    ]
    
    df_slice = enriched_df[cols_to_keep].copy()
    
    # Convert dates to string format for Excel representation
    df_slice['order_date'] = df_slice['order_date'].dt.strftime('%Y-%m-%d')
    df_slice['ship_date'] = df_slice['ship_date'].dt.strftime('%Y-%m-%d')
    
    aligns = {
        1: align_center, 2: align_center, 3: align_center, 4: align_center, 5: align_left,
        6: align_left, 7: align_left, 8: align_center, 9: align_left, 10: align_left,
        11: align_left, 12: align_left, 13: align_left,
        14: align_right, 15: align_right, 16: align_right, 17: align_right, 18: align_right, 19: align_right
    }
    
    formats = {
        3: FMT_DATE, 4: FMT_DATE,
        14: FMT_INTEGER, 15: FMT_CURRENCY, 16: FMT_PERCENT, 17: FMT_CURRENCY, 18: FMT_CURRENCY, 19: FMT_CURRENCY
    }
    
    headers = [
        "Sales ID", "Order ID", "Order Date", "Ship Date", "Ship Mode",
        "Customer Name", "Email Address", "Segment", "City", "State",
        "Product Name", "Category", "Sub-Category",
        "Qty", "Unit Price", "Discount", "Revenue", "Cost", "Profit"
    ]
    
    end_row = write_dataframe_to_sheet(
        ws, df_slice, start_row=1, start_col=1,
        headers=headers, alignments=aligns, formats=formats, freeze_headers=True
    )
    
    # 4. Conditional Formatting - Highlight negative profit rows with soft red text
    red_font = Font(color="9C0006", name=FONT_NAME, size=11)
    red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    ws.conditional_formatting.add(
        f"S2:S{end_row}",
        CellIsRule(operator="lessThan", formula=["0"], stopIfTrue=True, font=red_font, fill=red_fill)
    )
    
    # Auto-adjust
    auto_fit_columns(ws)

def build_raw_data_sheet(wb, raw_data_dict):
    """Creates a raw data sheet acting as a repository for validation."""
    # Write Customers
    ws_c = wb.create_sheet(title="Raw Customers")
    write_dataframe_to_sheet(ws_c, raw_data_dict['customers'], start_row=1, start_col=1, freeze_headers=True)
    auto_fit_columns(ws_c)
    
    # Write Products
    ws_p = wb.create_sheet(title="Raw Products")
    write_dataframe_to_sheet(ws_p, raw_data_dict['products'], start_row=1, start_col=1, freeze_headers=True)
    auto_fit_columns(ws_p)

def generate_excel_report(transformed_data: dict, analysis_results: dict, chart_paths: dict) -> str:
    """
    Orchestrates the creation of the complete professional multi-sheet Excel workbook.
    """
    logger.info("Starting Excel report creation pipeline...")
    
    # Create clean empty workbook
    wb = openpyxl.Workbook()
    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)
    
    try:
        # Build sheets
        build_kpi_dashboard_sheet(wb, analysis_results['kpis'])
        build_charts_sheet(wb, chart_paths)
        build_sales_summary_sheet(wb, analysis_results)
        build_product_analysis_sheet(wb, analysis_results)
        build_customer_analysis_sheet(wb, analysis_results)
        build_cleaned_data_sheet(wb, transformed_data['enriched_sales'])
        build_raw_data_sheet(wb, transformed_data)
        
        # Save workbook to reports directory
        os.makedirs(config.REPORTS_DIR, exist_ok=True)
        report_file_name = f"Executive_Sales_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        report_path = os.path.join(config.REPORTS_DIR, report_file_name)
        
        wb.save(report_path)
        logger.info(f"Excel report saved successfully at: {report_path}")
        
    except Exception as e:
        logger.error(f"Error in Excel generation: {e}")
        raise
    finally:
        wb.close()
        
    return report_path
