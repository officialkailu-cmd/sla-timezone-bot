from datetime import datetime, timedelta
import html
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="SLA Time Zone Table Generator")

IST = ZoneInfo("Asia/Kolkata")

# Alphabetically sorted world time zones (Standard, Summer & Daylight Savings)
TIMEZONE_OPTIONS: list[dict[str, str]] = [
    {"key": "ACDT", "label": "ACDT — Australian Central Daylight Time (UTC+10:30)", "header": "ACDT", "iana": "Australia/Adelaide"},
    {"key": "ACST", "label": "ACST — Australian Central Standard Time (UTC+9:30)", "header": "ACST", "iana": "Australia/Darwin"},
    {"key": "AEDT", "label": "AEDT — Australian Eastern Daylight Time (UTC+11)", "header": "AEDT", "iana": "Australia/Sydney"},
    {"key": "AEST", "label": "AEST — Australian Eastern Standard Time (UTC+10)", "header": "AEST", "iana": "Australia/Brisbane"},
    {"key": "AKDT", "label": "AKDT — Alaska Daylight Time (UTC-8)", "header": "AKDT", "iana": "America/Anchorage"},
    {"key": "AKST", "label": "AKST — Alaska Standard Time (UTC-9)", "header": "AKST", "iana": "America/Anchorage"},
    {"key": "ART", "label": "ART — Argentina Time (UTC-3)", "header": "ART", "iana": "America/Argentina/Buenos_Aires"},
    {"key": "AST_ARABIA", "label": "AST — Arabia Standard Time (UTC+3)", "header": "AST", "iana": "Asia/Riyadh"},
    {"key": "AST_ATLANTIC", "label": "AST — Atlantic Standard Time (UTC-4)", "header": "AST", "iana": "America/Halifax"},
    {"key": "AWST", "label": "AWST — Australian Western Standard Time (UTC+8)", "header": "AWST", "iana": "Australia/Perth"},
    {"key": "AZT", "label": "AZT — Azerbaijan Time (UTC+4)", "header": "AZT", "iana": "Asia/Baku"},
    {"key": "BDT", "label": "BDT — Bangladesh Time (UTC+6)", "header": "BDT", "iana": "Asia/Dhaka"},
    {"key": "BOT", "label": "BOT — Bolivia Time (UTC-4)", "header": "BOT", "iana": "America/La_Paz"},
    {"key": "BRT", "label": "BRT — Brasília Time (UTC-3)", "header": "BRT", "iana": "America/Sao_Paulo"},
    {"key": "BST_BRITISH", "label": "BST — British Summer Time (UTC+1)", "header": "BST", "iana": "Europe/London"},
    {"key": "CAT", "label": "CAT — Central Africa Time (UTC+2)", "header": "CAT", "iana": "Africa/Harare"},
    {"key": "CDT_CENTRAL", "label": "CDT — Central Daylight Time (UTC-5)", "header": "CDT", "iana": "America/Chicago"},
    {"key": "CDT_CUBA", "label": "CDT — Cuba Daylight Time (UTC-4)", "header": "CDT", "iana": "America/Havana"},
    {"key": "CEST", "label": "CEST — Central European Summer Time (UTC+2)", "header": "CEST", "iana": "Europe/Berlin"},
    {"key": "CET", "label": "CET — Central European Time (UTC+1)", "header": "CET", "iana": "Europe/Berlin"},
    {"key": "CHADT", "label": "CHADT — Chatham Daylight Time (UTC+13:45)", "header": "CHADT", "iana": "Pacific/Chatham"},
    {"key": "CHAST", "label": "CHAST — Chatham Standard Time (UTC+12:45)", "header": "CHAST", "iana": "Pacific/Chatham"},
    {"key": "CLST", "label": "CLST — Chile Summer Time (UTC-3)", "header": "CLST", "iana": "America/Santiago"},
    {"key": "CLT", "label": "CLT — Chile Standard Time (UTC-4)", "header": "CLT", "iana": "America/Santiago"},
    {"key": "COT", "label": "COT — Colombia Time (UTC-5)", "header": "COT", "iana": "America/Bogota"},
    {"key": "CST_CENTRAL", "label": "CST — Central Standard Time (UTC-6)", "header": "CST", "iana": "America/Chicago"},
    {"key": "CST_CHINA", "label": "CST — China Standard Time (UTC+8)", "header": "CST", "iana": "Asia/Shanghai"},
    {"key": "CST_CUBA", "label": "CST — Cuba Standard Time (UTC-5)", "header": "CST", "iana": "America/Havana"},
    {"key": "CVT", "label": "CVT — Cape Verde Time (UTC-1)", "header": "CVT", "iana": "Atlantic/Cape_Verde"},
    {"key": "EAT", "label": "EAT — East Africa Time (UTC+3)", "header": "EAT", "iana": "Africa/Nairobi"},
    {"key": "ECT", "label": "ECT — Ecuador Time (UTC-5)", "header": "ECT", "iana": "America/Guayaquil"},
    {"key": "EDT", "label": "EDT — Eastern Daylight Time (UTC-4)", "header": "EDT", "iana": "America/New_York"},
    {"key": "EEST", "label": "EEST — Eastern European Summer Time (UTC+3)", "header": "EEST", "iana": "Europe/Bucharest"},
    {"key": "EET", "label": "EET — Eastern European Time (UTC+2)", "header": "EET", "iana": "Europe/Bucharest"},
    {"key": "EST", "label": "EST — Eastern Standard Time (UTC-5)", "header": "EST", "iana": "America/New_York"},
    {"key": "FJT", "label": "FJT — Fiji Time (UTC+12)", "header": "FJT", "iana": "Pacific/Fiji"},
    {"key": "FKST", "label": "FKST — Falkland Islands Summer Time (UTC-3)", "header": "FKST", "iana": "Atlantic/Stanley"},
    {"key": "GALT", "label": "GALT — Galapagos Time (UTC-6)", "header": "GALT", "iana": "Pacific/Galapagos"},
    {"key": "GET", "label": "GET — Georgia Standard Time (UTC+4)", "header": "GET", "iana": "Asia/Tbilisi"},
    {"key": "GFT", "label": "GFT — French Guiana Time (UTC-3)", "header": "GFT", "iana": "America/Cayenne"},
    {"key": "GILT", "label": "GILT — Gilbert Island Time (UTC+12)", "header": "GILT", "iana": "Pacific/Tarawa"},
    {"key": "GMT", "label": "GMT — Greenwich Mean Time (UTC+0)", "header": "GMT", "iana": "Etc/GMT"},
    {"key": "GST", "label": "GST — Gulf Standard Time (UTC+4)", "header": "GST", "iana": "Asia/Dubai"},
    {"key": "GYT", "label": "GYT — Guyana Time (UTC-4)", "header": "GYT", "iana": "America/Guyana"},
    {"key": "HDT", "label": "HDT — Hawaii-Aleutian Daylight Time (UTC-9)", "header": "HDT", "iana": "America/Adak"},
    {"key": "HKT", "label": "HKT — Hong Kong Time (UTC+8)", "header": "HKT", "iana": "Asia/Hong_Kong"},
    {"key": "HST", "label": "HST — Hawaii-Aleutian Standard Time (UTC-10)", "header": "HST", "iana": "Pacific/Honolulu"},
    {"key": "ICT", "label": "ICT — Indochina Time (UTC+7)", "header": "ICT", "iana": "Asia/Bangkok"},
    {"key": "IRST", "label": "IRST — Iran Standard Time (UTC+3:30)", "header": "IRST", "iana": "Asia/Tehran"},
    {"key": "IST_INDIA", "label": "IST — India Standard Time (UTC+5:30)", "header": "IST", "iana": "Asia/Kolkata"},
    {"key": "IST_IRISH", "label": "IST — Irish Standard Time / Summer Time (UTC+1)", "header": "IST", "iana": "Europe/Dublin"},
    {"key": "IST_ISRAEL", "label": "IST — Israel Standard Time (UTC+2)", "header": "IST", "iana": "Asia/Jerusalem"},
    {"key": "JST", "label": "JST — Japan Standard Time (UTC+9)", "header": "JST", "iana": "Asia/Tokyo"},
    {"key": "KGT", "label": "KGT — Kyrgyzstan Time (UTC+6)", "header": "KGT", "iana": "Asia/Bishkek"},
    {"key": "KST", "label": "KST — Korea Standard Time (UTC+9)", "header": "KST", "iana": "Asia/Seoul"},
    {"key": "MART", "label": "MART — Marquesas Islands Time (UTC-9:30)", "header": "MART", "iana": "Pacific/Marquesas"},
    {"key": "MDT", "label": "MDT — Mountain Daylight Time (UTC-6)", "header": "MDT", "iana": "America/Denver"},
    {"key": "MSK", "label": "MSK — Moscow Standard Time (UTC+3)", "header": "MSK", "iana": "Europe/Moscow"},
    {"key": "MST", "label": "MST — Mountain Standard Time (UTC-7)", "header": "MST", "iana": "America/Denver"},
    {"key": "MUT", "label": "MUT — Mauritius Time (UTC+4)", "header": "MUT", "iana": "Indian/Mauritius"},
    {"key": "MVT", "label": "MVT — Maldives Time (UTC+5)", "header": "MVT", "iana": "Indian/Maldives"},
    {"key": "MYT", "label": "MYT — Malaysia Time (UTC+8)", "header": "MYT", "iana": "Asia/Kuala_Lumpur"},
    {"key": "NDT", "label": "NDT — Newfoundland Daylight Time (UTC-2:30)", "header": "NDT", "iana": "America/St_Johns"},
    {"key": "NPT", "label": "NPT — Nepal Time (UTC+5:45)", "header": "NPT", "iana": "Asia/Kathmandu"},
    {"key": "NST", "label": "NST — Newfoundland Standard Time (UTC-3:30)", "header": "NST", "iana": "America/St_Johns"},
    {"key": "NZDT", "label": "NZDT — New Zealand Daylight Time (UTC+13)", "header": "NZDT", "iana": "Pacific/Auckland"},
    {"key": "NZST", "label": "NZST — New Zealand Standard Time (UTC+12)", "header": "NZST", "iana": "Pacific/Auckland"},
    {"key": "PDT", "label": "PDT — Pacific Daylight Time (UTC-7)", "header": "PDT", "iana": "America/Los_Angeles"},
    {"key": "PET", "label": "PET — Peru Time (UTC-5)", "header": "PET", "iana": "America/Lima"},
    {"key": "PGT", "label": "PGT — Papua New Guinea Time (UTC+10)", "header": "PGT", "iana": "Pacific/Port_Moresby"},
    {"key": "PHOT", "label": "PHOT — Phoenix Island Time (UTC+13)", "header": "PHOT", "iana": "Pacific/Enderbury"},
    {"key": "PKT", "label": "PKT — Pakistan Standard Time (UTC+5)", "header": "PKT", "iana": "Asia/Karachi"},
    {"key": "PMDT", "label": "PMDT — Pierre & Miquelon Daylight Time (UTC-2)", "header": "PMDT", "iana": "America/Miquelon"},
    {"key": "PMST", "label": "PMST — Pierre & Miquelon Standard Time (UTC-3)", "header": "PMST", "iana": "America/Miquelon"},
    {"key": "PONT", "label": "PONT — Pohnpei Standard Time (UTC+11)", "header": "PONT", "iana": "Pacific/Pohnpei"},
    {"key": "PST", "label": "PST — Pacific Standard Time (UTC-8)", "header": "PST", "iana": "America/Los_Angeles"},
    {"key": "PYST", "label": "PYST — Paraguay Summer Time (UTC-3)", "header": "PYST", "iana": "America/Asuncion"},
    {"key": "PYT", "label": "PYT — Paraguay Time (UTC-4)", "header": "PYT", "iana": "America/Asuncion"},
    {"key": "RET", "label": "RET — Réunion Time (UTC+4)", "header": "RET", "iana": "Indian/Reunion"},
    {"key": "SAST", "label": "SAST — South Africa Standard Time (UTC+2)", "header": "SAST", "iana": "Africa/Johannesburg"},
    {"key": "SBT", "label": "SBT — Solomon Islands Time (UTC+11)", "header": "SBT", "iana": "Pacific/Guadalcanal"},
    {"key": "SCT", "label": "SCT — Seychelles Time (UTC+4)", "header": "SCT", "iana": "Indian/Mahe"},
    {"key": "SGT", "label": "SGT — Singapore Time (UTC+8)", "header": "SGT", "iana": "Asia/Singapore"},
    {"key": "SRT", "label": "SRT — Suriname Time (UTC-3)", "header": "SRT", "iana": "America/Paramaribo"},
    {"key": "SST", "label": "SST — Samoa Standard Time (UTC-11)", "header": "SST", "iana": "Pacific/Pago_Pago"},
    {"key": "TAHT", "label": "TAHT — Tahiti Time (UTC-10)", "header": "TAHT", "iana": "Pacific/Tahiti"},
    {"key": "TFT", "label": "TFT — French Southern and Antarctic Time (UTC+5)", "header": "TFT", "iana": "Indian/Kerguelen"},
    {"key": "TJT", "label": "TJT — Tajikistan Time (UTC+5)", "header": "TJT", "iana": "Asia/Dushanbe"},
    {"key": "TMT", "label": "TMT — Turkmenistan Time (UTC+5)", "header": "TMT", "iana": "Asia/Ashgabat"},
    {"key": "TOT", "label": "TOT — Tonga Time (UTC+13)", "header": "TOT", "iana": "Pacific/Tongatapu"},
    {"key": "TRT", "label": "TRT — Turkey Time (UTC+3)", "header": "TRT", "iana": "Europe/Istanbul"},
    {"key": "TVT", "label": "TVT — Tuvalu Time (UTC+12)", "header": "TVT", "iana": "Pacific/Funafuti"},
    {"key": "ULAT", "label": "ULAT — Ulaanbaatar Time (UTC+8)", "header": "ULAT", "iana": "Asia/Ulaanbaatar"},
    {"key": "UTC", "label": "UTC — Coordinated Universal Time (UTC+0)", "header": "UTC", "iana": "UTC"},
    {"key": "UYST", "label": "UYST — Uruguay Summer Time (UTC-2)", "header": "UYST", "iana": "America/Montevideo"},
    {"key": "UYT", "label": "UYT — Uruguay Standard Time (UTC-3)", "header": "UYT", "iana": "America/Montevideo"},
    {"key": "UZT", "label": "UZT — Uzbekistan Time (UTC+5)", "header": "UZT", "iana": "Asia/Tashkent"},
    {"key": "VET", "label": "VET — Venezuela Time (UTC-4)", "header": "VET", "iana": "America/Caracas"},
    {"key": "VLAT", "label": "VLAT — Vladivostok Time (UTC+10)", "header": "VLAT", "iana": "Asia/Vladivostok"},
    {"key": "VLAST", "label": "VLAST — Vladivostok Summer Time (UTC+11)", "header": "VLAST", "iana": "Asia/Vladivostok"},
    {"key": "WAKT", "label": "WAKT — Wake Island Time (UTC+12)", "header": "WAKT", "iana": "Pacific/Wake"},
    {"key": "WEST", "label": "WEST — Western European Summer Time (UTC+1)", "header": "WEST", "iana": "Europe/Lisbon"},
    {"key": "WET", "label": "WET — Western European Time (UTC+0)", "header": "WET", "iana": "Europe/Lisbon"},
    {"key": "WIB", "label": "WIB — Western Indonesian Time (UTC+7)", "header": "WIB", "iana": "Asia/Jakarta"},
    {"key": "WIT", "label": "WIT — Eastern Indonesian Time (UTC+9)", "header": "WIT", "iana": "Asia/Jayapura"},
    {"key": "WITA", "label": "WITA — Central Indonesian Time (UTC+8)", "header": "WITA", "iana": "Asia/Makassar"},
    {"key": "WST_AFRICA", "label": "WST — West Africa Time (UTC+1)", "header": "WST", "iana": "Africa/Lagos"},
    {"key": "WST_SAMOA", "label": "WST — West Samoa Time (UTC+13)", "header": "WST", "iana": "Pacific/Apia"},
    {"key": "YAKT", "label": "YAKT — Yakutsk Time (UTC+9)", "header": "YAKT", "iana": "Asia/Yakutsk"},
    {"key": "YEKT", "label": "YEKT — Yekaterinburg Time (UTC+5)", "header": "YEKT", "iana": "Asia/Yekaterinburg"},
]

TZ_BY_KEY: dict[str, dict[str, str]] = {item["key"]: item for item in TIMEZONE_OPTIONS}
TZ_BY_LABEL: dict[str, dict[str, str]] = {item["label"].upper(): item for item in TIMEZONE_OPTIONS}

TZ_ALIASES: dict[str, tuple[str, str]] = {}
for item in TIMEZONE_OPTIONS:
    TZ_ALIASES[item["key"].upper()] = (item["header"], item["iana"])
    TZ_ALIASES[item["label"].upper()] = (item["header"], item["iana"])
    prefix = item["label"].split("—")[0].strip().upper()
    if prefix and prefix not in TZ_ALIASES:
        TZ_ALIASES[prefix] = (item["header"], item["iana"])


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
    if upper in TZ_BY_LABEL:
        item = TZ_BY_LABEL[upper]
        return item["header"], ZoneInfo(item["iana"])

    if upper in TZ_ALIASES:
        header, iana_name = TZ_ALIASES[upper]
        return header, ZoneInfo(iana_name)

    # Allow typing just the code before '—' or ' ' if unique
    code_only = upper.split("—")[0].split()[0].strip() if cleaned else ""
    if code_only and code_only in TZ_ALIASES:
        header, iana_name = TZ_ALIASES[code_only]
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
    if hours < 8:
        return "4 to 8 Hours"
    if hours < 12:
        return "8 to 12 Hours"
    if hours < 24:
        return "12 to 24 Hours"
    if hours < 48:
        return "24 to 48 Hours"
    if hours < 72:
        return "48 to 72 Hours"
    if hours <= 120:
        return "3 to 5 DAYS"
    return "5+ DAYS"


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


def format_display_tz_value(selected_tz: str) -> str:
    cleaned = selected_tz.strip()
    if cleaned in TZ_BY_KEY:
        return TZ_BY_KEY[cleaned]["label"]
    upper = cleaned.upper()
    if upper in TZ_BY_LABEL:
        return TZ_BY_LABEL[upper]["label"]
    return cleaned


def build_tz_datalist_html() -> str:
    items = [
        f'<option value="{html.escape(item["label"])}"></option>'
        for item in TIMEZONE_OPTIONS
    ]
    return "\n            ".join(items)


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

    tz_datalist_html = build_tz_datalist_html()
    display_tz_val = format_display_tz_value(client_timezone)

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
    input {{ width: 100%; padding: 8px 10px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px; box-sizing: border-box; background: #fff; }}
    .btn-submit {{ margin-top: 18px; padding: 10px 18px; background: #2563eb; color: white; border: none; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
    .hint {{ font-size: 12px; color: #6b7280; margin-top: 4px; }}
  </style>
</head>
<body>
  <div class="container">
    <h2 style="margin-top: 0;">Client vs. IST Schedule Table Bot</h2>
    <p style="color: #4b5563; font-size: 14px;">Enter all times in <strong>IST</strong>. Type or pick the <strong>Client Time Zone</strong> (A–Z list including Standard, Summer &amp; Daylight time zones).</p>
    {error_block}
    <form class="card" method="post" action="/generate">
      <div class="grid">
        <div>
          <label for="client_timezone">Client Time Zone (Type to Search &amp; Pick)</label>
          <input
            id="client_timezone"
            name="client_timezone"
            list="tz_options_list"
            value="{html.escape(display_tz_val)}"
            placeholder="Type EST, AEDT, CET, AST..."
            autocomplete="off"
            required
          />
          <datalist id="tz_options_list">
            {tz_datalist_html}
          </datalist>
          <div class="hint">A–Z sorted: includes AEDT, AEST, CET, CEST, EST, EDT, AST, etc.</div>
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
          <input id="turnaround" name="turnaround" value="{html.escape(turnaround)}" placeholder="Auto-calculated in intervals (e.g., 4 to 8 Hours, 48 to 72 Hours, 3 to 5 DAYS, 5+ DAYS)" />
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
