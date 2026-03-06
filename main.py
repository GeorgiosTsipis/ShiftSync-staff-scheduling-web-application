from pathlib import Path
from datetime import date, timedelta

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import database as db
from models import ROLES, SHIFTS, DAYS, WeekSchedule

app = FastAPI(title="ShiftSync")

BASE_DIR  = Path(__file__).parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

db.init_db()


# ── Helpers ──────────────────────────────────────────────────────────────
def monday_of_week(d: date) -> date:
    return d - timedelta(days=d.weekday())

def week_from_str(week_str: str | None) -> date:
    if week_str:
        try:
            return monday_of_week(date.fromisoformat(week_str))
        except ValueError:
            pass
    return monday_of_week(date.today())


# ── Index — weekly calendar ───────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request, week: str = None):
    week_start = week_from_str(week)
    week_end   = week_start + timedelta(days=6)
    ws         = str(week_start)

    shifts    = db.get_shifts_for_week(ws)
    conflicts = db.detect_conflicts(ws)
    staff     = db.get_all_staff()

    schedule = WeekSchedule(
        week_start=str(week_start),
        week_end=str(week_end),
        shifts=shifts,
        conflicts=conflicts,
        staff_list=staff,
    )

    return templates.TemplateResponse("index.html", {
        "request":    request,
        "schedule":   schedule,
        "days":       DAYS,
        "shifts":     SHIFTS,
        "prev_week":  str(week_start - timedelta(weeks=1)),
        "next_week":  str(week_start + timedelta(weeks=1)),
        "today":      str(date.today()),
        "staff":      staff,
        "roles":      ROLES,
    })


# ── Assign shift ──────────────────────────────────────────────────────────
@app.post("/shift/assign")
async def assign_shift(
    staff_id:   int  = Form(...),
    day:        str  = Form(...),
    shift_type: str  = Form(...),
    week_start: str  = Form(...),
    note:       str  = Form(""),
):
    db.assign_shift(staff_id, day, shift_type, week_start, note)
    return RedirectResponse(f"/?week={week_start}", status_code=303)


# ── Remove shift ──────────────────────────────────────────────────────────
@app.post("/shift/remove")
async def remove_shift(shift_id: int = Form(...), week_start: str = Form(...)):
    db.remove_shift(shift_id)
    return RedirectResponse(f"/?week={week_start}", status_code=303)


# ── Clear whole week ──────────────────────────────────────────────────────
@app.post("/shift/clear-week")
async def clear_week(week_start: str = Form(...)):
    db.clear_week(week_start)
    return RedirectResponse(f"/?week={week_start}", status_code=303)


# ── Staff page ────────────────────────────────────────────────────────────
@app.get("/staff", response_class=HTMLResponse)
async def staff_page(request: Request):
    return templates.TemplateResponse("staff.html", {
        "request": request,
        "staff":   db.get_all_staff(active_only=False),
        "roles":   ROLES,
    })


@app.post("/staff/add")
async def add_staff(
    name:  str = Form(...),
    role:  str = Form(...),
    phone: str = Form(""),
    email: str = Form(""),
):
    db.add_staff(name, role, phone, email)
    return RedirectResponse("/staff", status_code=303)


@app.post("/staff/edit")
async def edit_staff(
    staff_id: int = Form(...),
    name:     str = Form(...),
    role:     str = Form(...),
    phone:    str = Form(""),
    email:    str = Form(""),
):
    db.update_staff(staff_id, name, role, phone, email)
    return RedirectResponse("/staff", status_code=303)


@app.post("/staff/remove")
async def remove_staff(staff_id: int = Form(...)):
    db.deactivate_staff(staff_id)
    return RedirectResponse("/staff", status_code=303)


# ── PDF export ────────────────────────────────────────────────────────────
@app.get("/export/pdf")
async def export_pdf(week: str = None):
    try:
        from weasyprint import HTML as WeasyprintHTML
    except ImportError:
        raise HTTPException(status_code=500, detail="weasyprint not installed. Run: pip install weasyprint")

    week_start = week_from_str(week)
    week_end   = week_start + timedelta(days=6)
    ws         = str(week_start)

    shifts    = db.get_shifts_for_week(ws)
    conflicts = db.detect_conflicts(ws)
    staff     = db.get_all_staff()

    schedule = WeekSchedule(
        week_start=str(week_start),
        week_end=str(week_end),
        shifts=shifts,
        conflicts=conflicts,
        staff_list=staff,
    )

    # Render print template
    from fastapi.templating import Jinja2Templates as JT
    t = JT(directory=BASE_DIR / "templates")
    html_content = t.get_template("print.html").render({
        "schedule": schedule,
        "days":     DAYS,
        "shifts":   SHIFTS,
    })

    pdf_bytes = WeasyprintHTML(string=html_content).write_pdf()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="schedule_{ws}.pdf"'}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)