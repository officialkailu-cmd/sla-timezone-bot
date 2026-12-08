from datetime import datetime, timedelta
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="SLA Time Zone Table Generator")

IST = ZoneInfo("Asia/Kolkata")

# Common time zone aliases mapped to IANA time zones (automatically handle DST)
TZ_ALIASES = {
    "CET": "Europe/Berlin",
    "CEST": "Europe/Berlin",
    "GMT": "Europe/London",
    "BST": "Europe/London",
    "UTC": "UTC",
    "EST": "America/New_York",
    "EDT": "America/New_York",
    "CST": "America/Chicago",
    "CDT": "America/Chicago",
    "MST": "America/Denver",
    "MDT": "America/Denver",
    "PST": "America/Los_Angeles",
    "PDT": "America/Los_Angeles",
    "IST": "Asia/Kolkata",
    "SGT": "Asia/Singapore",
    "GST": "Asia/Dubai",
    "AEST": "Australia/Sydney",
    "AEDT": "Australia/Sydney",
}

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
    upper = cleaned.upper()
    iana_name = TZ_ALIASES.get(upper, cleaned)
    label = upper if upper in TZ_ALIASES else cleaned
    return label, ZoneInfo(iana_name)


def parse_timestamp(raw: Optional[str], tz: ZoneInfo) -> Optional[datetime]:
    if not raw:
        return None
    s = raw.strip()
    if not s or s.upper() in {"NA", "N/A", "NONE", "-"}:
        return None

    # Normalize common formats like "8th Dec 3.30PM" or "8th Dec 8PM"
    now_ist = datetime.now(IST)
    s_clean = s.replace("st ", " ").replace("nd ", " ").replace("rd ", " ").replace("th ", " ")

    # If year is omitted (e.g., "8 Dec 3.30PM" or "8 Dec 8PM"), append current year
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

    # Fallback to ISO format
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

    # SLA bracket helper if desired; otherwise exact hours
    if 48 <= total_hours <= 72:
        return "48-72 hours"

    rounded = round(total_hours, 1)
    if rounded.is_integer():
        return f"{int(rounded)} hours"
    return f"{rounded} hours"


class TableRequest(BaseModel):
    client_timezone: str = "CET"
    acknowledged_time: str
    requested_deadline: Optional[str] = "NA"
    agreed_deadline: Optional[str] = "NA"
    turnaround: Optional[str] = None


def generate_table_data(req: TableRequest) -> dict:
    tz_label, client_tz = resolve_timezone(req.client_timezone)

    ack_client = parse_timestamp(req.acknowledged_time, client_tz)
    req_client = parse_timestamp(req.requested_deadline, client_tz)
    agreed_client = parse_timestamp(req.agreed_deadline, client_tz)

    ack_ist = ack_client.astimezone(IST) if ack_client else None
    req_ist = req_client.astimezone(IST) if req_client else None
    agreed_ist = agreed_client.astimezone(IST) if agreed_client else None

    turnaround_val = compute_turnaround(ack_client, agreed_client, req.turnaround)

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
    tz_label = data["tz_label"]
    turnaround = data["turnaround"]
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
          <td style="font-weight: 600; padding: 8px 12px;">{r0["label"]}</td>
          <td style="padding: 8px 12px;">{r0["client"]}</td>
          <td style="padding: 8px 12px;">{r0["ist"]}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">{r1["label"]}</td>
          <td style="padding: 8px 12px;">{r1["client"]}</td>
          <td style="padding: 8px 12px;">{r1["ist"]}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">{r2["label"]}</td>
          <td style="padding: 8px 12px;">{r2["client"]}</td>
          <td style="padding: 8px 12px;">{r2["ist"]}</td>
        </tr>
        <tr>
          <td style="font-weight: 600; padding: 8px 12px;">Turnaround</td>
          <td colspan="2" style="text-align: center; padding: 8px 12px;">{turnaround}</td>
        </tr>
      </tbody>
    </table>
    """


def render_page(
    client_timezone: str = "CET",
    acknowledged_time: str = "8 Dec 3.30PM",
    requested_deadline: str = "NA",
    agreed_deadline: str = "10 Dec 5.30PM",
    turnaround: str = "48-72 hours",
    result_table_html: Optional[str] = None,
    error_msg: Optional[str] = None,
) -> str:
    error_block = (
        f'<div style="background:#fee2e2;color:#991b1b;padding:10px 14px;border-radius:6px;margin-bottom:16px;">{error_msg}</div>'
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
    input, select {{ width: 100%; padding: 8px 10px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px; box-sizing: border-box; }}
    .btn-submit {{ margin-top: 18px; padding: 10px 18px; background: #2563eb; color: white; border: none; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
    .hint {{ font-size: 12px; color: #6b7280; margin-top: 4px; }}
  </style>
</head>
<body>
  <div class="container">
    <h2 style="margin-top: 0;">Client vs. IST Schedule Table Bot</h2>
    <p style="color: #4b5563; font-size: 14px;">Enter timestamps in the client's time zone. Leave deadlines blank or as <code>NA</code> when not applicable.</p>
    {error_block}
    <form class="card" method="post" action="/generate">
      <div class="grid">
        <div>
          <label for="client_timezone">Client Time Zone</label>
          <input id="client_timezone" name="client_timezone" value="{client_timezone}" required />
          <div class="hint">e.g., CET, EST, PST, GMT, or Europe/Berlin</div>
        </div>
        <div>
          <label for="acknowledged_time">Acknowledged Time</label>
          <input id="acknowledged_time" name="acknowledged_time" value="{acknowledged_time}" required />
          <div class="hint">e.g., 8 Dec 3.30PM or 2026-12-08 15:30</div>
        </div>
        <div>
          <label for="requested_deadline">Requested Deadline</label>
          <input id="requested_deadline" name="requested_deadline" value="{requested_deadline}" />
        </div>
        <div>
          <label for="agreed_deadline">Agreed Deadline</label>
          <input id="agreed_deadline" name="agreed_deadline" value="{agreed_deadline}" />
        </div>
        <div style="grid-column: span 2;">
          <label for="turnaround">Turnaround (Optional Override)</label>
          <input id="turnaround" name="turnaround" value="{turnaround}" />
          <div class="hint">Leave blank to auto-calculate from Acknowledged Time to Agreed Deadline</div>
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