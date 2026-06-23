import pandas as pd
import gradio as gr
import datetime
import pytz
import re
import base64
import qrcode
import os

# --- SESSION TIMES --- EDIT HERE TO CHANGE SESSION TIME
global_fn_start_time = datetime.time(8, 20)   # 8:20 AM
global_fn_end_time = datetime.time(12, 59)    # 12:59 PM
global_an_start_time = datetime.time(13, 00)  # 1:00 PM
global_an_end_time = datetime.time(18, 45)    # 6:45 PM

# --- QR CODE & PDF GENERATION ---
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def generate_poster_pdf():
    """Generate a PDF poster with QR code for the exam seating finder"""
    
    hf_space_url = "https://huggingface.co/spaces/nahtanavles/exam-seating-finder"
    
    # Generate QR code if it doesn't exist
    if not os.path.exists("qr_code.png"):
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=12,
            border=4,
        )
        qr.add_data(hf_space_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save("qr_code.png")
        print("✅ QR Code generated for poster")
    
    # Create PDF
    pdf_filename = "Exam_Seating_Finder.pdf"
    page_width, page_height = landscape(A4)
    c = canvas.Canvas(pdf_filename, pagesize=landscape(A4))
    
    # Background
    c.setFillColorRGB(0.98, 0.98, 0.98)
    c.rect(0, 0, page_width, page_height, fill=1, stroke=0)
    
    # Border
    c.setStrokeColorRGB(0.2, 0.3, 0.6)
    c.setLineWidth(3)
    c.rect(10*mm, 10*mm, page_width-20*mm, page_height-20*mm)
    
    # Logo
    try:
        logo = ImageReader("AU_logo.png")
        logo_width = 35*mm
        logo_height = 40*mm
        logo_x = 20*mm
        logo_y = page_height - 70*mm
        c.drawImage(logo, logo_x, logo_y, width=logo_width, height=logo_height, preserveAspectRatio=True)
    except:
        print("⚠️ AU Logo not found, skipping logo")
    
    # Title
    c.setFont("Helvetica-Bold", 26)
    c.setFillColorRGB(0.1, 0.1, 0.4)
    title_y = page_height - 45*mm
    title_text = "ANNA UNIVERSITY"
    title_width = c.stringWidth(title_text, "Helvetica-Bold", 26)
    c.drawString((page_width - title_width)/2, title_y, title_text)
    
    c.setFont("Helvetica-Bold", 20)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    subtitle_y = title_y - 14*mm
    subtitle_text = "APRIL/MAY 2026 EXAMINATIONS"
    subtitle_width = c.stringWidth(subtitle_text, "Helvetica-Bold", 20)
    c.drawString((page_width - subtitle_width)/2, subtitle_y, subtitle_text)
    
    c.setFont("Helvetica", 16)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    college_y = subtitle_y - 10*mm
    college_text = "9532: University VOC College of Engineering"
    college_width = c.stringWidth(college_text, "Helvetica", 16)
    c.drawString((page_width - college_width)/2, college_y, college_text)
    
    # QR Code
    qr_y = college_y - 65*mm
    qr_size = 75*mm
    try:
        qr_img = ImageReader("qr_code.png")
        qr_x = (page_width - qr_size)/2
        c.drawImage(qr_img, qr_x, qr_y, width=qr_size, height=qr_size, preserveAspectRatio=True)
        
        c.setFont("Helvetica-Bold", 16)
        c.setFillColorRGB(0.1, 0.1, 0.4)
        label_y = qr_y - 12*mm
        label_text = "SCAN TO FIND YOUR SEAT"
        label_width = c.stringWidth(label_text, "Helvetica-Bold", 16)
        c.drawString((page_width - label_width)/2, label_y, label_text)
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0.4, 0.4, 0.4)
        url_y = qr_y - 22*mm
        url_text = "huggingface.co/spaces/nahtanavles/exam-seating-finder"
        url_width = c.stringWidth(url_text, "Helvetica", 10)
        c.drawString((page_width - url_width)/2, url_y, url_text)
    except Exception as e:
        print(f"⚠️ Error adding QR code to PDF: {e}")
    
    # Instructions Box
    box_y = 25*mm
    box_height = 38*mm
    box_width = page_width - 40*mm
    box_x = 20*mm
    
    c.setFillColorRGB(0.95, 0.97, 1.0)
    c.setStrokeColorRGB(0.2, 0.3, 0.6)
    c.setLineWidth(1)
    c.rect(box_x, box_y, box_width, box_height, fill=1, stroke=1)
    
    c.setFont("Helvetica-Bold", 13)
    c.setFillColorRGB(0.1, 0.1, 0.4)
    c.drawString(box_x + 10*mm, box_y + box_height - 7*mm, "📱 HOW TO USE:")
    
    c.setFont("Helvetica", 11.5)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    y_pos = box_y + box_height - 16*mm
    c.drawString(box_x + 10*mm, y_pos, "1. Scan the QR code with your phone's camera")
    y_pos -= 8*mm
    c.drawString(box_x + 10*mm, y_pos, "2. Enter your Registration Number")
    y_pos -= 8*mm
    c.drawString(box_x + 10*mm, y_pos, "3. Get your Hall and Seat number instantly")
    y_pos -= 8*mm
    c.setFont("Helvetica-Bold", 10)
    c.setFillColorRGB(0.8, 0.2, 0.2)
    c.drawString(box_x + 10*mm, y_pos, "✅ Works for ALL exam days - shows TODAY's seating")
    
    # Footer
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    footer_y = 15*mm
    footer_text = "Developed by: SELVANATHAN T, AP-EEE & SABARIRAM C, AP-CSE | UVOCCE Exam Cell"
    footer_width = c.stringWidth(footer_text, "Helvetica", 9)
    c.drawString((page_width - footer_width)/2, footer_y, footer_text)
    
    c.save()
    print(f"✅ PDF Poster generated: {pdf_filename}")
    return pdf_filename

# --- GENERATE QR CODE & PDF BEFORE APP LAUNCH ---
print("📱 Generating QR Code and PDF Poster...")
generate_poster_pdf()

# --- GOOGLE SHEET CONFIGURATION ---
google_sheet_id = "1KSG3LpDCTZCUGcQGjs-n9X0P19stbwRXYCaBYBD0VrU"
export_url = f"https://docs.google.com/spreadsheets/d/{google_sheet_id}/export?format=xlsx"
file_path = export_url

# --- TIMEZONE - FIXED FOR CORRECT IST ---
ist_timezone = pytz.timezone('Asia/Kolkata')

def get_ist_now():
    """Get current IST datetime object - CORRECT WAY"""
    now_utc = datetime.datetime.now(pytz.UTC)
    return now_utc.astimezone(ist_timezone)

def get_current_time():
    """Get current IST time as formatted string"""
    now_ist = get_ist_now()
    return now_ist.strftime('%I:%M:%S %p')

# --- CACHING ---
cached_df = None
cached_num_cols = None
cached_sheet_date = None
last_refresh_time = None

# --- HELPER FUNCTIONS ---
def time_to_minutes(t):
    """Convert time to minutes since midnight for easy comparison"""
    return t.hour * 60 + t.minute

def is_within_session():
    """Check if current IST time is within FN or AN session."""
    now_ist = get_ist_now()
    current_minutes = time_to_minutes(now_ist.time())
    
    fn_start = time_to_minutes(global_fn_start_time)
    fn_end = time_to_minutes(global_fn_end_time)
    an_start = time_to_minutes(global_an_start_time)
    an_end = time_to_minutes(global_an_end_time)
    
    return (fn_start <= current_minutes <= fn_end) or \
           (an_start <= current_minutes <= an_end)

def get_access_info_markdown():
    """Single-line access info - NO CLOCK"""
    now_ist = get_ist_now()
    current_minutes = time_to_minutes(now_ist.time())
    
    fn_start = time_to_minutes(global_fn_start_time)
    fn_end = time_to_minutes(global_fn_end_time)
    an_start = time_to_minutes(global_an_start_time)
    an_end = time_to_minutes(global_an_end_time)
    
    # Determine status with emoji
    if fn_start <= current_minutes <= fn_end:
        status_emoji = "🟢"
        status_text = "FN Session Open"
    elif an_start <= current_minutes <= an_end:
        status_emoji = "🟢"
        status_text = "AN Session Open"
    else:
        status_emoji = "🔴"
        status_text = "Closed"
    
    # Single line format - NO CLOCK
    return f"""
**{status_emoji} {status_text}** | FN: `{global_fn_start_time.strftime('%I:%M %p')}`-`{global_fn_end_time.strftime('%I:%M %p')}` | AN: `{global_an_start_time.strftime('%I:%M %p')}`-`{global_an_end_time.strftime('%I:%M %p')}`
"""

# --- REFRESH SHEET FUNCTION (10-MINUTE INTERVAL, ONLY DURING SESSIONS) ---
def refresh_sheet():
    global cached_df, cached_num_cols, cached_sheet_date, last_refresh_time
    
    # Skip refresh if outside exam hours
    if not is_within_session():
        print(f"⏰ [{get_current_time()}] Outside exam hours. Skipping refresh.")
        return
    
    try:
        now_ist = get_ist_now()
        today_sheet = now_ist.strftime('%d.%m.%Y')
        print(f"🔄 [{get_current_time()}] Refreshing data for {today_sheet}...")
        
        excel_data = pd.ExcelFile(file_path)
        
        if today_sheet not in excel_data.sheet_names:
            cached_df = None
            cached_num_cols = None
            cached_sheet_date = today_sheet
            last_refresh_time = now_ist
            print(f"⏰ [{get_current_time()}] No schedule for {today_sheet}")
            return
        
        temp_df = pd.read_excel(file_path, sheet_name=today_sheet, header=None)
        num_actual_cols = temp_df.shape[1]
        
        reg_col_dtypes = {i: str for i in range(3, num_actual_cols, 2)}
        df = pd.read_excel(file_path, sheet_name=today_sheet, header=None, dtype=reg_col_dtypes)
        
        def extract_hall(val):
            if pd.notna(val):
                hall_str = str(val).strip()
                match = re.search(r'\d+', hall_str)
                if match:
                    return int(match.group())
            return None
        
        df['processed_hall'] = df[1].apply(extract_hall).ffill()
        df['processed_session'] = (
            df[0]
            .apply(lambda x: str(x).strip() if pd.notna(x) and str(x).strip() in ["FN", "AN"] else None)
            .ffill()
        )
        
        cached_df = df
        cached_num_cols = num_actual_cols
        cached_sheet_date = today_sheet
        last_refresh_time = now_ist
        
        print(f"✅ [{get_current_time()}] Sheet refreshed successfully - {today_sheet}")
        
    except Exception as e:
        print(f"❌ Refresh error: {e}")
        cached_df = None
        cached_num_cols = None
        cached_sheet_date = today_sheet
        last_refresh_time = get_ist_now()

# Initial refresh
refresh_sheet()

# --- SEARCH FUNCTION ---
def search_student(regno):
    regno = str(regno).strip()
    
    try:
        now_ist = get_ist_now()
        current_date_ist = now_ist.date()
        current_time_ist = now_ist.time()
        date_to_use = current_date_ist.strftime('%d.%m.%Y')
        
        # Check if current time falls within valid session
        if global_fn_start_time <= current_time_ist <= global_fn_end_time:
            session_to_use = "FN"
        elif global_an_start_time <= current_time_ist <= global_an_end_time:
            session_to_use = "AN"
        else:
            return (
                f"Access denied. Interface available only during:\n"
                f"FN: {global_fn_start_time.strftime('%I:%M %p')} - {global_fn_end_time.strftime('%I:%M %p')}\n"
                f"AN: {global_an_start_time.strftime('%I:%M %p')} - {global_an_end_time.strftime('%I:%M %p')}"
            )
        
        # Check if data exists for today
        if cached_df is None or cached_sheet_date != date_to_use:
            if cached_sheet_date == date_to_use and cached_df is None:
                return f"No examination schedule data available for today ({date_to_use}). Refresh failed or sheet is empty."
            else:
                return f"No examination schedule found for today ({date_to_use})."
        
        # Search for registration number
        df = cached_df
        num_actual_cols = cached_num_cols
        matches = []
        
        for i in range(len(df)):
            row = df.iloc[i]
            current_session_in_sheet = row['processed_session']
            current_hall = row['processed_hall']
            
            for seat_col_idx in range(2, num_actual_cols - 1, 2):
                reg_col_idx = seat_col_idx + 1
                seat = row[seat_col_idx]
                reg = row[reg_col_idx]
                
                if pd.isna(seat) or pd.isna(reg):
                    continue
                
                reg_str = str(reg).strip()
                
                if reg_str == regno:
                    matches.append({
                        "session": current_session_in_sheet,
                        "hall": current_hall,
                        "seat": seat
                    })
        
        if not matches:
            return f"Registration Number {regno} not found for {date_to_use}."
        
        for match in matches:
            if match["session"] == session_to_use:
                return (
                    f"Hall: {int(match['hall'])} | "
                    f"Seat: {match['seat']} | "
                    f"Date: {date_to_use} | "
                    f"Session: {match['session']}"
                )
        
        sessions_found = ", ".join(sorted(set(m["session"] for m in matches)))
        return (
            f"Registration Number {regno} exists in session(s): "
            f"{sessions_found}, but not in the currently active "
            f"{session_to_use} session."
        )
        
    except Exception as e:
        return f"Error: {str(e)}"

# --- CSS WITH DARK MODE SUPPORT ---
custom_css = """
    /* Force light background for the entire app */
    .gradio-container {
        text-align: center;
        max-width: 100% !important;
        background-color: #ffffff !important;
        color: #000000 !important;
    }
    
    /* Force all text to be dark */
    .gradio-container, 
    .gradio-container *,
    .gradio-container label,
    .gradio-container .label-text,
    .gradio-container .gr-box,
    .gradio-container .gr-text,
    .gradio-container p,
    .gradio-container h1,
    .gradio-container h2,
    .gradio-container h3,
    .gradio-container h4,
    .gradio-container span,
    .gradio-container div {
        color: #000000 !important;
    }
    
    /* Header styles */
    .header-content {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
        flex-wrap: wrap;
        background-color: #ffffff !important;
    }
    
    .header-content img {
        height: 60px;
        margin-right: 10px;
    }
    
    .header-text {
        text-align: center;
    }
    
    .header-text h1 {
        margin: 0;
        font-size: 1.5em;
        color: #000000 !important;
    }
    
    .header-text h2 {
        margin: 0;
        font-size: 1em;
        color: #333333 !important;
    }
    
    /* Input box styles */
    #reg_input_box > label {
        background-color: #e6f7ff !important;
        padding: 5px 10px;
        border-radius: 5px;
        color: #000000 !important;
    }
    
    #reg_input_box input {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #cccccc !important;
    }
    
    #search_button_elem {
        background-color: #e6ffe6 !important;
        color: #000000 !important;
        border: 1px solid #cceccc !important;
    }
    
    #search_button_elem:hover {
        background-color: #d4f5d4 !important;
    }
    
    /* Output box styles */
    #output_text_box > label {
        background-color: #fffacd !important;
        padding: 5px 10px;
        border-radius: 5px;
        color: #000000 !important;
    }
    
    #output_text_box textarea {
        background-color: #fffacd !important;
        color: #000000 !important;
        border: 1px solid #e0e0b8 !important;
        height: 70px;
    }
    
    /* Access info styles */
    #access_info {
        background-color: #f8f9fa !important;
        padding: 8px !important;
        border-radius: 5px !important;
        border: 1px solid #e0e0e0 !important;
        color: #000000 !important;
    }
    
    #access_info * {
        color: #000000 !important;
    }
    
    /* Clock styles */
    .gr-textbox input {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #cccccc !important;
    }
    
    /* Watermark styles */
    .watermark {
        text-align: center;
        font-size: 0.7em;
        color: #666666 !important;
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px solid #eeeeee !important;
    }
    
    .watermark * {
        color: #666666 !important;
    }
    
    /* Force all markdown text to be dark */
    .md, .md * {
        color: #000000 !important;
    }
    
    /* Dark mode overrides - force everything to stay light */
    @media (prefers-color-scheme: dark) {
        .gradio-container,
        .gradio-container .gr-box,
        .gradio-container .gr-form,
        .gradio-container .panel {
            background-color: #ffffff !important;
        }
        
        .gradio-container *,
        .gradio-container .md,
        .gradio-container .md *,
        .gradio-container label,
        .gradio-container .label-text,
        .gradio-container .gr-text,
        .gradio-container p,
        .gradio-container h1,
        .gradio-container h2,
        .gradio-container h3,
        .gradio-container h4,
        .gradio-container span {
            color: #000000 !important;
        }
        
        .header-content {
            background-color: #ffffff !important;
        }
        
        #access_info {
            background-color: #f8f9fa !important;
            border-color: #d0d0d0 !important;
        }
        
        #access_info * {
            color: #000000 !important;
        }
        
        #reg_input_box input {
            background-color: #ffffff !important;
            color: #000000 !important;
            border-color: #bbbbbb !important;
        }
        
        #output_text_box textarea {
            background-color: #fffacd !important;
            color: #000000 !important;
            border-color: #cccc99 !important;
        }
    }
    
    /* Mobile optimization */
    @media (max-width: 600px) {
        .header-content img {
            height: 40px;
        }
        .header-text h1 {
            font-size: 1.1em;
        }
        .header-text h2 {
            font-size: 0.8em;
        }
        #output_text_box textarea {
            height: 50px;
        }
        .watermark {
            font-size: 0.6em;
        }
        #access_info {
            font-size: 0.85em !important;
            padding: 5px !important;
        }
    }
"""

# --- LOGO ---
logo_path = "AU_logo.png"
with open(logo_path, "rb") as image_file:
    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
logo_data_uri = f"data:image/png;base64,{encoded_string}"

# --- GRADIO INTERFACE ---
with gr.Blocks(title="Exam Seating Finder", theme=gr.themes.Soft()) as app:
    gr.HTML(f"""
        <style>{custom_css}</style>
        <div class="header-content">
            <img src="{logo_data_uri}" alt="AU Logo">
            <div class="header-text">
                <h1>Anna University Examinations</h1>
                <h2>APRIL/MAY 2026 | 9532: UVOC College of Engineering</h2>
            </div>
        </div>
    """)
    
    # Access Info - Compact Single Line (NO CLOCK)
    access_info_display = gr.Markdown(
        get_access_info_markdown(), 
        label="📋 Session Status",
        elem_id="access_info"
    )
    
    # Update access info every 30 seconds
    timer_access = gr.Timer(30)
    timer_access.tick(fn=get_access_info_markdown, outputs=access_info_display)
    
    # --- Search Interface (prominent, no scrolling needed) ---
    with gr.Row():
        reg_input = gr.Textbox(
            label="🔍 Enter Registration Number", 
            placeholder="e.g., 953224105003", 
            elem_id="reg_input_box",
            scale=3
        )
        search_button = gr.Button("🔍 Search", elem_id="search_button_elem", scale=1)
    
    output_text = gr.Textbox(
        label="📍 Hall and Seat Number", 
        elem_id="output_text_box",
        interactive=False
    )
    
    search_button.click(fn=search_student, inputs=reg_input, outputs=output_text)
    
    # Allow Enter key to search
    reg_input.submit(fn=search_student, inputs=reg_input, outputs=output_text)
    
    # Watermark
    gr.HTML(
        "<div class='watermark'>Developed by: SELVANATHAN T, AP-EEE & SABARIRAM C, AP-CSE | UVOCCE Exam Cell</div>"
        "<div class='watermark'>Seating Finder v1.0 | Auto-refresh every 10 mins during exam hours</div>"
    )

# --- LAUNCH APP ---
app.launch()