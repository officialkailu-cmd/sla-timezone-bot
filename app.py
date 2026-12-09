from datetime import datetime, timedelta
import html
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="SLA Time Zone Table Generator")

IST = ZoneInfo("Asia/Kolkata")

# Each dropdown option has a unique key, display label, header label, and IANA zone
TIMEZONE_OPTIONS: list[dict[str, str]] = [
    {"key": "CET", "label": "Central European Time (CET)", "header": "CET", "iana": "Europe/Berlin"},
    {"key": "CEST", "label": "Central European Summer Time (CEST)", "header": "CEST", "iana": "Europe/Berlin"},
    {"key": "AST_ARABIC", "label": "Arabic Standard Time (AST - UTC+3)", "header": "AST", "iana": "Asia/Riyadh"},
    {"key": "AST_ATLANTIC", "label": "Atlantic Standard Time (AST - UTC-4)", "header": "AST", "iana": "America/Halifax"},
    {"key": "GMT", "label": "Greenwich Mean Time (GMT)", "header": "GMT", "iana": "Etc/GMT"},
    {"key": "BST", "label": "British Summer Time (BST)", "header": "BST", "iana": "Europe/London"},
    {"key": "WET", "label": "Western European Time (WET)", "header": "WET", "iana": "Europe/Lisbon"},
    {"key": "EET", "label": "Eastern European Time (EET)", "header": "EET", "iana": "Europe/Bucharest"},
    {"key": "EEST", "label": "Eastern European Summer Time (EEST)", "header": "EEST", "iana": "Europe/Bucharest"},
    {"key": "MSK", "label": "Moscow Standard Time (MSK)", "header": "MSK", "iana": "Europe/Moscow"},
    {"key": "GST", "label": "Gulf Standard Time (GST)", "header": "GST", "iana": "Asia/Dubai"},
    {"key": "IRST", "label": "Iran Standard Time (IRST)", "header": "IRST", "iana": "Asia/Tehran"},
    {"key": "PKT", "label": "Pakistan Standard Time (PKT)", "header": "PKT", "iana": "Asia/Karachi"},
    {"key": "IST", "label": "India Standard Time (IST)", "header": "IST", "iana": "Asia/Kolkata"},
    {"key": "NPT", "label": "Nepal Time (NPT)", "header": "NPT", "iana": "Asia/Kathmandu"},
    {"key": "BST_BD", "label": "Bangladesh Standard Time (BST)", "header": "BST", "iana": "Asia/Dhaka"},
    {"key": "MMT", "label": "Myanmar Time (MMT)", "header": "MMT", "iana": "Asia/Yangon"},
    {"key": "ICT", "label": "Indochina Time (ICT)", "header": "ICT", "iana": "Asia/Bangkok"},
    {"key": "SGT", "label": "Singapore Time (SGT)", "header": "SGT", "iana": "Asia/Singapore"},
    {"key": "CST_CHINA", "label": "China Standard Time (CST)", "header": "CST", "iana": "Asia/Shanghai"},
    {"key": "HKT", "label": "Hong Kong Time (HKT)", "header": "HKT", "iana": "Asia/Hong_Kong"},
    {"key": "JST", "label": "Japan Standard Time (JST)", "header": "JST", "iana": "Asia/Tokyo"},
    {"key": "KST", "label": "Korea Standard Time (KST)", "header": "KST", "iana": "Asia/Seoul"},
    {"key": "AWST", "label": "Australian Western Standard Time (AWST)", "header": "AWST", "iana": "Australia/Perth"},
    {"key": "ACST", "label": "Australian Central Standard Time (ACST)", "header": "ACST", "iana": "Australia/Adelaide"},
    {"key": "AEST", "label": "Australian Eastern Standard Time (AEST)", "header": "AEST", "iana": "Australia/Sydney"},
    {"key": "NZST", "label": "New Zealand Standard Time (NZST)", "header": "NZST", "iana": "Pacific/Auckland"},
    {"key": "NZDT", "label": "New Zealand Daylight Time (NZDT)", "header": "NZDT", "iana": "Pacific/Auckland"},
    {"key": "HST", "label": "Hawaii-Aleutian Standard Time (HST)", "header": "HST", "iana": "Pacific/Honolulu"},
    {"key": "AKST", "label": "Alaska Standard Time (AKST)", "header": "AKST", "iana": "America/Anchorage"},
    {"key": "AKDT", "label": "Alaska Daylight Time (AKDT)", "header": "AKDT", "iana": "America/Anchorage"},
    {"key": "PST", "label": "Pacific Standard Time (PST)", "header": "PST", "iana": "America/Los_Angeles"},
    {"key": "PDT", "label": "Pacific Daylight Time (PDT)", "header": "PDT", "iana": "America/Los_Angeles"},
    {"key": "MST", "label": "Mountain Standard Time (MST)", "header": "MST", "iana": "America/Denver"},
    {"key": "MDT", "label": "Mountain Daylight Time (MDT)", "header": "MDT", "iana": "America/Denver"},
    {"key": "CST", "label": "Central Standard Time (CST)", "header": "CST", "iana": "America/Chicago"},
    {"key": "CDT", "label": "Central Daylight Time (CDT)", "header": "CDT", "iana": "America/Chicago"},
    {"key": "EST", "label": "Eastern Standard Time (EST)", "header": "EST", "iana": "America/New_York"},
    {"key": "EDT", "label": "Eastern Daylight Time (EDT)", "header": "EDT", "iana": "America/New_York"},
    {"key": "BRT", "label": "Brasília Time (BRT)", "header": "BRT", "iana": "America/Sao_Paulo"},
    {"key": "ART", "label": "Argentina Time (ART)", "header": "ART", "iana": "America/Argentina/Buenos_Aires"},
    {"key": "SAST", "label": "South Africa Standard Time (SAST)", "header": "SAST", "iana": "Africa/Johannesburg"},
    {"key": "EAT", "label": "East Africa Time (EAT)", "header": "EAT", "iana": "Africa/Nairobi"},
    {"key": "WAT", "label": "West Africa Time (WAT)", "header": "WAT", "iana": "Africa/Lagos"},
    {"key": "UTC", "label": "Coordinated Universal Time (UTC)", "header": "UTC", "iana": "UTC"},
]

TZ_BY_KEY: dict[str, dict[str, str]] = {item["key"]: item for item in TIMEZONE_OPTIONS}

TZ_ALIASES: dict[str, tuple[str, str]] = {
    item["key"].upper(): (item["header"], item["iana"]) for item in TIMEZONE_OPTIONS
}
TZ_ALIASES.update({
    "CET": ("CET", "Europe/Berlin"),
    "CEST": ("CEST", "Europe/Berlin"),
    "GMT": ("GMT", "Etc/GMT"),
    "BST": ("BST", "Europe/London"),
    "WET": ("WET", "Europe/Lisbon"),
    "EET": ("EET", "Europe/Bucharest"),
    "EEST": ("EEST", "Europe/Bucharest"),
    "MSK": ("MSK", "Europe/Moscow"),
    "GST": ("GST", "Asia/Dubai"),
    "IRST": ("IRST", "Asia/Tehran"),
    "PKT": ("PKT", "Asia/Karachi"),
    "IST": ("IST", "Asia/Kolkata"),
    "NPT": ("NPT", "Asia/Kathmandu"),
    "MMT": ("MMT", "Asia/Yangon"),
    "ICT": ("ICT", "Asia/Bangkok"),
    "SGT": ("SGT", "Asia/Singapore"),
    "HKT": ("HKT", "Asia/Hong_Kong"),
    "JST": ("JST", "Asia/Tokyo"),
    "KST": ("KST", "Asia/Seoul"),
    "AWST": ("AWST", "Australia/Perth"),
    "ACST": ("ACST", "Australia/Adelaide"),
    "AEST": ("AEST", "Australia/Sydney"),
    "NZST": ("NZST", "Pacific/Auckland"),
    "NZDT": ("NZDT", "Pacific/Auckland"),
    "HST": ("HST", "Pacific/Honolulu"),
    "AKST": ("AKST", "America/Anchorage"),
    "AKDT": ("AKDT", "America/Anchorage"),
    "PST": ("PST", "America/Los_Angeles"),
    "PDT": ("PDT", "America/Los_Angeles"),
    "MST": ("MST", "America/Denver"),
    "MDT": ("MDT", "America/Denver"),
    "CST": ("CST", "America/Chicago"),
    "CDT": ("CDT", "America/Chicago"),
    "EST": ("EST", "America/New_York"),
    "EDT": ("EDT", "America/New_York"),
    "BRT": ("BRT", "America/Sao_Paulo"),
    "ART": ("ART", "America/Argentina/Buenos_Aires"),
    "SAST": ("SAST", "Africa/Johannesburg"),
    "EAT": ("EAT", "Africa/Nairobi"),
    "WAT": ("WAT", "Africa/Lagos"),
    "UTC": ("UTC", "UTC"),
})

COMMON_INPUT_FORMATS = [
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M",
    "%d/%m/%Y %H:%M",
    "%d-%m-%Y %H:%M",
    "%d %b %Y %I:%M %p",
    "%d %b %Y %I.%M%p",
    "%d %b %Y %I%p",
    "%d %B %Y %I:%M %p",
]


def resolve_timezone(tz_input: str) -> tuple[str, ZoneInfo]:
    cleaned = tz_input.strip()
    if cleaned in TZ_BY_KEY:
        item = TZ_BY_KEY[cleaned]
        return item["header"], ZoneInfo(item["iana"])
    upper = cleaned.upper()
    if upper in TZ_ALIASES:
        header, iana_name = TZ_ALIASES[upper]
        return header, ZoneInfo(iana_name)
    return cleaned, ZoneInfo(cleaned)


def parse_timestamp(raw: Optional[str], tz: ZoneInfo) -> Optional[datetime]:
    if not raw:
        return None
    s = raw.strip()
    if not s or s.upper() in {"NA", "N/A", "NONE", "-"}:
        return None

    now_ist = datetime.now(IST)
    s_clean = (
        s.replace("st ", " ")
        .replace("nd ", " ")
        .replace("rd ", " ")
        .replace("th ", " ")
    )

    for fmt_no_year in [
        "%d %b %I.%M%p",
        "%d %b %I:%M%p",
        "%d %b %I%p",
        "%d %b %I.%M %p",
        "%d %b %I:%M %p",
        "%d %b %I %p",
        "%d %b %H:%M",
    ]:
        try:
            dt_naive = datetime.strptime(s_clean, fmt_no_year).replace(year=now_ist.year)
            return dt_naive.replace(tzinfo=tz)
        except ValueError:
            continue

    for fmt in COMMON_INPUT_FORMATS:
        try:
            dt_naive = datetime.strptime(s_clean, fmt)
            return dt_naive.replace(tzinfo=tz)
        except ValueError:
            continue

    dt_iso = datetime.fromisoformat(s)
    if dt_iso.tzinfo is None:
        return dt_iso.replace(tzinfo=tz)
    return dt_iso.astimezone(tz)


def ordinal_day(day: int) -> str:
    if 11 <= day <= 13:
        return f"{day}th"
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return f"{day}{suffix}"


def format_display_dt(dt: Optional[datetime]) -> str:
    if dt is None:
        return "NA"
    day_str = ordinal_day(dt.day)
    month_str = dt.strftime("%b")
    if dt.minute == 0:
        time_str = dt.strftime("%-I%p")
    else:
        time_str = dt.strftime("%-I.%M%p")
    return f"{day_str} {month_str} {time_str}"


def hours_to_interval(hours: float) -> str:
    if hours < 8:           # Minimum is 4 to 8 hours even if less than 4 hours
        return "4 to 8 hours"
    if hours < 12:
        return "8 to 12 hours"
    if hours < 24:
        return "12 to 24 hours"
    if hours < 48:
        return "24 to 48 hours"
    if hours < 72:
        return "48 to 72 hours"
    if hours <= 120:        # 3 to 5 days
        return "3 to 5 days"
    if hours <= 168:        # 5 to 7 days
        return "5 to 7 days"
    if hours <= 192:        # Around 1 week (up to 8 days)
        return "1 week"
    if hours <= 504:        # 1 to 3 weeks (up to 21 days)
        return "1 to 3 weeks"
    if hours <= 840:        # 3 to 5 weeks (up to 35 days)
        return "3 to 5 weeks"
    return "5 weeks and plus"


def compute_turnaround(
    ack_dt: Optional[datetime],
    agreed_dt: Optional[datetime],
    turnaround_override: Optional[str],
) -> str:
    if turnaround_override and turnaround_override.strip():
        return turnaround_override.strip()

    if not ack_dt or not agreed_dt:
        return "NA"

    diff: timedelta = agreed_dt - ack_dt
    total_hours = diff.total_seconds() / 3600
    return hours_to_interval(total_hours)


class TableRequest(BaseModel):
    client_timezone: str = "CET"
    acknowledged_time: str
    requested_deadline: Optional[str] = "NA"
    agreed_deadline: Optional[str] = "NA"
    turnaround: Optional[str] = None


def generate_table_data(req: TableRequest) -> dict:
    tz_label, client_tz = resolve_timezone(req.client_timezone)

    # All entered times are in IST; convert them to the selected Client Time Zone
    ack_ist = parse_timestamp(req.acknowledged_time, IST)
    req_ist = parse_timestamp(req.requested_deadline, IST)
    agreed_ist = parse_timestamp(req.agreed_deadline, IST)

    ack_client = ack_ist.astimezone(client_tz) if ack_ist else None
    req_client = req_ist.astimezone(client_tz) if req_ist else None
    agreed_client = agreed_ist.astimezone(client_tz) if agreed_ist else None

    turnaround_val = compute_turnaround(ack_ist, agreed_ist, req.turnaround)

    return {
        "tz_label": tz_label,
        "rows": [
            {
                "label": "Acknowledged time",
                "client": format_display_dt(ack_client),
                "ist": format_display_dt(ack_ist),
            },
            {
                "label": "Requested Deadline",
                "client": format_display_dt(req_client),
                "ist": format_display_dt(req_ist),
            },
            {
                "label": "Agreed Deadline",
                "client": format_display_dt(agreed_client),
                "ist": format_display_dt(agreed_ist),
            },
        ],
        "turnaround": turnaround_val,
    }


def render_html_table(data: dict) -> str:
    r0, r1, r2 = data["rows"]
    tz_label = html.escape(data["tz_label"])
    turnaround = html.escape(data["turnaround"])
    return f"""
    <table id="slaTable" border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; font-family: Arial, sans-serif; font-size: 14px; min-width: 520px;">
      <thead>
        <tr style="background-color: #f3f4f6;">
          <th style="text-align: left; padding: 8px 12px;"></th>
          <th style="text-align: left; padding: 8px 12px;">Client Time Zone ({tz_label})</th>
          <th style="text-align: left; padding: 8px 12px;">IST Time Zone</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">{html.escape(r0["label"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r0["client"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r0["ist"])}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">{html.escape(r1["label"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r1["client"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r1["ist"])}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">{html.escape(r2["label"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r2["client"])}</td>
          <td style="padding: 8px 12px;">{html.escape(r2["ist"])}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">Turnaround</td>
          <td colspan="2" style="text-align: center; padding: 8px 12px;">{turnaround}</td>
        </tr>
      </tbody>
    </table>
    """


def build_tz_options_html(selected_tz: str) -> str:
    options = []
    matched = False
    for item in TIMEZONE_OPTIONS:
        is_selected = selected_tz == item["key"] or selected_tz.upper() == item["key"].upper()
        if is_selected:
            matched = True
        sel_attr = " selected" if is_selected else ""
        options.append(
            f'<option value="{html.escape(item["key"])}"{sel_attr}>{html.escape(item["label"])}</option>'
        )
    if not matched and selected_tz:
        options.insert(
            0,
            f'<option value="{html.escape(selected_tz)}" selected>{html.escape(selected_tz)}</option>',
        )
    return "\n            ".join(options)


def render_page(
    client_timezone: str = "CET",
    acknowledged_time: str = "8 Dec 8PM",
    requested_deadline: str = "NA",
    agreed_deadline: str = "10 Dec 10PM",
    turnaround: str = "",
    result_table_html: Optional[str] = None,
    error_msg: Optional[str] = None,
) -> str:
    error_block = (
        f'<div style="background:#fee2e2;color:#991b1b;padding:10px 14px;border-radius:6px;margin-bottom:16px;">{html.escape(error_msg)}</div>'
        if error_msg
        else ""
    )

    result_block = ""
    if result_table_html:
        result_block = f"""
        <div style="margin-top: 24px; padding: 20px; border: 1px solid #e5e7eb; border-radius: 8px; background: #ffffff;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <h3 style="margin: 0; font-size: 16px;">Generated Table</h3>
            <button type="button" onclick="copyRichTable()" style="padding: 6px 12px; background: #111827; color: #fff; border: none; border-radius: 6px; cursor: pointer;">
              Copy Table
            </button>
          </div>
          <div id="copyStatus" style="font-size: 12px; color: #059669; margin-bottom: 8px; height: 16px;"></div>
          {result_table_html}
        </div>
        """

    tz_options_html = build_tz_options_html(client_timezone)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SLA Time Zone Table Generator</title>
  <style>
    body {{ font-family: Arial, sans-serif; background: #f9fafb; color: #111827; margin: 0; padding: 32px 16px; }}
    .container {{ max-width: 720px; margin: 0 auto; }}
    .card {{ background: #ffffff; padding: 24px; border-radius: 10px; border: 1px solid #e5e7eb; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
    label {{ display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; }}
    input, select {{ width: 100%; padding: 8px 10px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px; box-sizing: border-box; background: #fff; }}
    .btn-submit {{ margin-top: 18px; padding: 10px 18px; background: #2563eb; color: white; border: none; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
    .hint {{ font-size: 12px; color: #6b7280; margin-top: 4px; }}
  </style>
</head>
<body>
  <div class="container">
    <h2 style="margin-top: 0;">Client vs. IST Schedule Table Bot</h2>
    <p style="color: #4b5563; font-size: 14px;">Enter all times in <strong>IST</strong>. Select the <strong>Client Time Zone</strong> from the dropdown to convert.</p>
    {error_block}
    <form class="card" method="post" action="/generate">
      <div class="grid">
        <div>
          <label for="client_timezone">Client Time Zone</label>
          <select id="client_timezone" name="client_timezone" required>
            {tz_options_html}
          </select>
          <div class="hint">Includes CET, Arabic Standard Time (AST), Atlantic Standard Time (AST), and more</div>
        </div>
        <div>
          <label for="acknowledged_time">Acknowledged Time (IST)</label>
          <input id="acknowledged_time" name="acknowledged_time" value="{html.escape(acknowledged_time)}" required />
          <div class="hint">Enter in IST, e.g., 8 Dec 8PM or 8 Dec 3.30PM</div>
        </div>
        <div>
          <label for="requested_deadline">Requested Deadline (IST)</label>
          <input id="requested_deadline" name="requested_deadline" value="{html.escape(requested_deadline)}" />
          <div class="hint">Enter in IST or NA</div>
        </div>
        <div>
          <label for="agreed_deadline">Agreed Deadline (IST)</label>
          <input id="agreed_deadline" name="agreed_deadline" value="{html.escape(agreed_deadline)}" />
          <div class="hint">Enter in IST or NA</div>
        </div>
        <div style="grid-column: span 2;">
          <label for="turnaround">Turnaround (Optional Override)</label>
          <input id="turnaround" name="turnaround" value="{html.escape(turnaround)}" placeholder="Auto-calculated in intervals (e.g., 4 to 8 hours, 48 to 72 hours, 3 to 5 days)" />
          <div class="hint">Leave blank to auto-calculate interval from Acknowledged Time to Agreed Deadline</div>
        </div>
      </div>
      <button type="submit" class="btn-submit">Generate Table</button>
    </form>
    {result_block}
  </div>

  <script>
    async function copyRichTable() {{
      const table = document.getElementById("slaTable");
      const status = document.getElementById("copyStatus");
      if (!table) return;
      try {{
        const htmlBlob = new Blob([table.outerHTML], {{ type: "text/html" }});
        const textBlob = new Blob([table.innerText], {{ type: "text/plain" }});
        await navigator.clipboard.write([
          new ClipboardItem({{ "text/html": htmlBlob, "text/plain": textBlob }})
        ]);
        status.textContent = "Copied formatted table to clipboard!";
      }} catch (err) {{
        const range = document.createRange();
        range.selectNode(table);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        document.execCommand("copy");
        window.getSelection().removeAllRanges();
        status.textContent = "Copied table to clipboard!";
      }}
    }}
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return render_page()


@app.post("/generate", response_class=HTMLResponse)
def generate_form(
    client_timezone: str = Form(...),
    acknowledged_time: str = Form(...),
    requested_deadline: str = Form("NA"),
    agreed_deadline: str = Form("NA"),
    turnaround: str = Form(""),
):
    try:
        req = TableRequest(
            client_timezone=client_timezone,
            acknowledged_time=acknowledged_time,
            requested_deadline=requested_deadline,
            agreed_deadline=agreed_deadline,
            turnaround=turnaround,
        )
        data = generate_table_data(req)
        table_html = render_html_table(data)
        return render_page(
            client_timezone=client_timezone,
            acknowledged_time=acknowledged_time,
            requested_deadline=requested_deadline,
            agreed_deadline=agreed_deadline,
            turnaround=turnaround,
            result_table_html=table_html,
        )
    except Exception as exc:
        return render_page(
            client_timezone=client_timezone,
            acknowledged_time=acknowledged_time,
            requested_deadline=requested_deadline,
            agreed_deadline=agreed_deadline,
            turnaround=turnaround,
            error_msg=f"Could not parse input: {exc}",
        )


@app.post("/api/table")
def api_table(req: TableRequest):
    data = generate_table_data(req)
    data["html_table"] = render_html_table(data)
    return data