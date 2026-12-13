"""Flask web application for Student Grade Management System."""

import csv
import io
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request, send_from_directory

from src.application.grading_service import GradingService, describe_grade
from src.application.student_service import StudentService
from src.application.subject_service import SubjectService
from src.common.exceptions import DatabaseError, DuplicateError, NotFoundError, ValidationError
from src.infrastructure.database.connection import get_db_manager, initialize_database
from src.infrastructure.database.models import (
    AssessmentModel,
    GradeModel,
    GradingConfigurationModel,
    StudentModel,
    SubjectModel,
)

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "src" / "presentation" / "assets"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "src" / "web" / "templates"),
    static_folder=str(BASE_DIR / "src" / "web" / "static"),
)

# Initialize database on import (works for both `python web_app.py` and gunicorn)
initialize_database()


@app.after_request
def add_no_cache_headers(response):
    """Prevent browser/CDN caching on dynamic API endpoints."""
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


def _serialize_config(cfg):
    return {
        "id": cfg.id,
        "name": cfg.name,
        "grading_mode": cfg.grading_mode,
        "min_grade": float(cfg.min_grade),
        "max_grade": float(cfg.max_grade),
        "passing_grade": float(cfg.passing_grade),
        "conditional_grade": float(cfg.conditional_grade) if cfg.conditional_grade is not None else None,
        "grade_increment": float(cfg.grade_increment),
        "rounding_precision": cfg.rounding_precision,
        "is_active": cfg.is_active,
    }


@app.route("/")
def index():
    """Render the main web application shell."""
    return render_template("index.html")


@app.route("/assets/<path:filename>")
def serve_assets(filename: str):
    """Serve the shared SVG logo and Lucide icons."""
    return send_from_directory(str(ASSETS_DIR), filename)


IS_EPHEMERAL_SERVER = bool(os.environ.get("VERCEL")) and not bool(
    os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
)


def _export_full_state(session) -> dict:
    """Serialize all students, subjects, grades, and active config."""
    students = StudentService(session).get_all_students()
    subjects = SubjectService(session).get_all_subjects()
    grading_svc = GradingService(session)
    active_cfg = grading_svc.get_active_config()
    grades = session.query(GradeModel).all()
    subj_code_by_id = {sb.id: sb.code for sb in subjects}
    stu_num_by_id = {st.id: st.student_id_num for st in students}

    return {
        "ephemeral": IS_EPHEMERAL_SERVER,
        "active_config_name": active_cfg.name,
        "passing_grade": str(active_cfg.passing_grade),
        "conditional_grade": str(active_cfg.conditional_grade) if active_cfg.conditional_grade is not None else None,
        "students": [
            {
                "student_id_num": s.student_id_num,
                "first_name": s.first_name,
                "last_name": s.last_name,
                "course": s.course,
                "year_level": s.year_level,
                "status": s.status,
            }
            for s in students
        ],
        "subjects": [
            {
                "code": sb.code,
                "name": sb.name,
                "credits": str(sb.credits),
            }
            for sb in subjects
        ],
        "grades": [
            {
                "student_id_num": stu_num_by_id.get(g.student_id),
                "subject_code": subj_code_by_id.get(g.subject_id),
                "grade_value": str(g.grade_value) if g.grade_value is not None else None,
                "notes": g.notes,
            }
            for g in grades
            if g.student_id in stu_num_by_id and g.subject_id in subj_code_by_id
        ],
    }


@app.route("/api/state", methods=["GET"])
def api_get_state():
    """Return full database snapshot and whether storage is ephemeral."""
    with get_db_manager().session_scope() as session:
        return jsonify(_export_full_state(session))


@app.route("/api/state", methods=["POST"])
def api_restore_state():
    """Restore snapshot into an ephemeral serverless instance."""
    data = request.get_json(force=True) or {}
    with get_db_manager().session_scope() as session:
        is_empty = session.query(StudentModel).count() == 0 and session.query(SubjectModel).count() == 0
        if not is_empty:
            if not (IS_EPHEMERAL_SERVER and data.get("force")):
                return jsonify(_export_full_state(session))
            # Replace partial stale state on ephemeral container with latest client snapshot
            session.query(GradeModel).delete()
            session.query(AssessmentModel).delete()
            session.query(SubjectModel).delete()
            session.query(StudentModel).delete()
            session.flush()

        subj_svc = SubjectService(session)
        stu_svc = StudentService(session)
        grad_svc = GradingService(session)

        # Restore active grading config
        cfg_name = data.get("active_config_name")
        if cfg_name:
            for c in grad_svc.get_all_configs():
                if c.name == cfg_name:
                    grad_svc.set_active_config(c.id)
                    if data.get("passing_grade"):
                        cond = Decimal(str(data["conditional_grade"])) if data.get("conditional_grade") else None
                        grad_svc.update_passing_grade(c.id, Decimal(str(data["passing_grade"])), cond)
                    break

        subj_by_code = {}
        for sb in data.get("subjects", []):
            created = subj_svc.create_subject(sb["code"], sb["name"], Decimal(str(sb["credits"])))
            subj_by_code[created.code] = created.id

        stu_by_num = {}
        for st in data.get("students", []):
            created = stu_svc.create_student(
                student_id_num=st["student_id_num"],
                first_name=st["first_name"],
                last_name=st["last_name"],
                course=st.get("course"),
                year_level=st.get("year_level"),
                status=st.get("status", "ACTIVE"),
            )
            stu_by_num[created.student_id_num] = created.id

        ungraded_by_stu = {}
        for g in data.get("grades", []):
            sid = stu_by_num.get(g.get("student_id_num"))
            sbid = subj_by_code.get(g.get("subject_code"))
            if not sid or not sbid:
                continue
            if g.get("grade_value") is not None:
                grad_svc.upsert_grade(sid, sbid, Decimal(str(g["grade_value"])), g.get("notes"))
            else:
                ungraded_by_stu.setdefault(sid, []).append(sbid)

        for sid, sbids in ungraded_by_stu.items():
            existing = grad_svc.get_student_registered_subject_ids(sid)
            grad_svc.set_student_subjects(sid, list(set(existing) | set(sbids)))

        return jsonify(_export_full_state(session))


@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    """Return live dashboard metrics, recent students, and grade highlights."""
    with get_db_manager().session_scope() as session:
        students = StudentService(session).get_all_students()
        subjects = SubjectService(session).get_all_subjects()
        grading_svc = GradingService(session)
        config = grading_svc.get_active_config()
        analytics = grading_svc.get_grade_analytics()

    status_counts = {"ACTIVE": 0, "INACTIVE": 0, "GRADUATED": 0, "WITHDRAWN": 0}
    for s in students:
        status_counts[s.status] = status_counts.get(s.status, 0) + 1

    recent = sorted(students, key=lambda s: s.id, reverse=True)[:8]
    prec = config.rounding_precision
    return jsonify({
        "total_students": len(students),
        "total_subjects": len(subjects),
        "passing_students": analytics.passing_students,
        "failing_students": analytics.failing_students,
        "status_counts": status_counts,
        "config": _serialize_config(config),
        "class_average": f"{analytics.class_average:.{prec}f}" if analytics.class_average is not None else None,
        "highest_grade": {
            "value": f"{analytics.highest_grade.grade_value:.{prec}f}",
            "student": analytics.highest_grade.student_name,
            "subject": analytics.highest_grade.subject_code,
        } if analytics.highest_grade else None,
        "lowest_grade": {
            "value": f"{analytics.lowest_grade.grade_value:.{prec}f}",
            "student": analytics.lowest_grade.student_name,
            "subject": analytics.lowest_grade.subject_code,
        } if analytics.lowest_grade else None,
        "recent_students": [
            {
                "id": s.id,
                "student_id_num": s.student_id_num,
                "full_name": f"{s.last_name}, {s.first_name}",
                "course": s.course or "—",
                "year_level": s.year_level,
                "status": s.status,
            }
            for s in recent
        ],
    })


@app.route("/api/students", methods=["GET"])
def api_get_students():
    with get_db_manager().session_scope() as session:
        students = StudentService(session).get_all_students()
        grading_svc = GradingService(session)
        items = []
        for s in students:
            items.append({
                "id": s.id,
                "student_id_num": s.student_id_num,
                "first_name": s.first_name,
                "last_name": s.last_name,
                "course": s.course or "",
                "year_level": s.year_level,
                "status": s.status,
                "subject_ids": grading_svc.get_student_registered_subject_ids(s.id),
            })
    return jsonify(items)


@app.route("/api/students", methods=["POST"])
def api_create_student():
    data = request.get_json(force=True) or {}
    try:
        year = int(data["year_level"]) if data.get("year_level") else None
        with get_db_manager().session_scope() as session:
            student = StudentService(session).create_student(
                student_id_num=data.get("student_id_num", ""),
                first_name=data.get("first_name", ""),
                last_name=data.get("last_name", ""),
                course=data.get("course") or None,
                year_level=year,
                status=data.get("status", "ACTIVE"),
            )
            if data.get("subject_ids"):
                GradingService(session).set_student_subjects(
                    student.id, [int(x) for x in data["subject_ids"]]
                )
            state = _export_full_state(session)
        return jsonify({"id": student.id, "state": state}), 201
    except (ValidationError, DuplicateError) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def api_update_student(student_id: int):
    data = request.get_json(force=True) or {}
    try:
        year = int(data["year_level"]) if data.get("year_level") else None
        with get_db_manager().session_scope() as session:
            StudentService(session).update_student(
                student_id=student_id,
                student_id_num=data.get("student_id_num", ""),
                first_name=data.get("first_name", ""),
                last_name=data.get("last_name", ""),
                course=data.get("course") or None,
                year_level=year,
                status=data.get("status", "ACTIVE"),
            )
            GradingService(session).set_student_subjects(
                student_id, [int(x) for x in data.get("subject_ids", [])]
            )
            state = _export_full_state(session)
        return jsonify({"ok": True, "state": state})
    except (ValidationError, DuplicateError, NotFoundError) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def api_delete_student(student_id: int):
    with get_db_manager().session_scope() as session:
        deleted = StudentService(session).delete_student(student_id)
        if not deleted:
            return jsonify({"error": "Student not found"}), 404
        state = _export_full_state(session)
    return jsonify({"ok": True, "state": state})


@app.route("/api/subjects", methods=["GET"])
def api_get_subjects():
    with get_db_manager().session_scope() as session:
        subjects = SubjectService(session).get_all_subjects()
    return jsonify([
        {
            "id": subj.id,
            "code": subj.code,
            "name": subj.name,
            "credits": float(subj.credits),
        }
        for subj in subjects
    ])


@app.route("/api/subjects", methods=["POST"])
def api_create_subject():
    data = request.get_json(force=True) or {}
    try:
        credits = Decimal(str(data.get("credits", "3.0")))
        with get_db_manager().session_scope() as session:
            subj = SubjectService(session).create_subject(
                data.get("code", ""), data.get("name", ""), credits
            )
            state = _export_full_state(session)
        return jsonify({"id": subj.id, "state": state}), 201
    except (ValidationError, DuplicateError, InvalidOperation) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/subjects/<int:subject_id>", methods=["PUT"])
def api_update_subject(subject_id: int):
    data = request.get_json(force=True) or {}
    try:
        credits = Decimal(str(data.get("credits", "3.0")))
        with get_db_manager().session_scope() as session:
            SubjectService(session).update_subject(
                subject_id, data.get("code", ""), data.get("name", ""), credits
            )
            state = _export_full_state(session)
        return jsonify({"ok": True, "state": state})
    except (ValidationError, DuplicateError, NotFoundError, InvalidOperation) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/subjects/<int:subject_id>", methods=["DELETE"])
def api_delete_subject(subject_id: int):
    with get_db_manager().session_scope() as session:
        deleted = SubjectService(session).delete_subject(subject_id)
        if not deleted:
            return jsonify({"error": "Subject not found"}), 404
        state = _export_full_state(session)
    return jsonify({"ok": True, "state": state})


@app.route("/api/grades", methods=["GET"])
def api_get_grades():
    with get_db_manager().session_scope() as session:
        svc = GradingService(session)
        cfg = svc.get_active_config()
        grades = svc.get_all_grades()
    prec = cfg.rounding_precision
    return jsonify({
        "config": _serialize_config(cfg),
        "grades": [
            {
                "id": g.id,
                "student_id": g.student_id,
                "student_id_num": g.student_id_num,
                "student_name": g.student_name,
                "subject_id": g.subject_id,
                "subject_code": g.subject_code,
                "subject_name": g.subject_name,
                "credits": float(g.credits),
                "grade_value": f"{g.grade_value:.{prec}f}",
                "remarks": g.remarks,
                "status": g.status.value,
                "notes": g.notes,
            }
            for g in grades
        ],
    })


@app.route("/api/grades", methods=["POST"])
def api_upsert_grade():
    data = request.get_json(force=True) or {}
    try:
        val = Decimal(str(data.get("grade_value", "")))
        with get_db_manager().session_scope() as session:
            grade = GradingService(session).upsert_grade(
                int(data["student_id"]),
                int(data["subject_id"]),
                val,
                data.get("notes"),
            )
            state = _export_full_state(session)
        return jsonify({"id": grade.id, "state": state}), 201
    except (ValidationError, DatabaseError, KeyError, ValueError, InvalidOperation) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/grades/<int:grade_id>", methods=["DELETE"])
def api_delete_grade(grade_id: int):
    with get_db_manager().session_scope() as session:
        deleted = GradingService(session).delete_grade(grade_id)
        if not deleted:
            return jsonify({"error": "Grade not found"}), 404
        state = _export_full_state(session)
    return jsonify({"ok": True, "state": state})


@app.route("/api/reports", methods=["GET"])
def api_reports():
    with get_db_manager().session_scope() as session:
        svc = GradingService(session)
        cfg = svc.get_active_config()
        summaries = svc.get_student_summaries()
        analytics = svc.get_grade_analytics()
    prec = cfg.rounding_precision
    return jsonify({
        "config": _serialize_config(cfg),
        "analytics": {
            "total_grades": analytics.total_grades,
            "class_average": f"{analytics.class_average:.{prec}f}" if analytics.class_average is not None else None,
            "passing_students": analytics.passing_students,
            "failing_students": analytics.failing_students,
            "highest_grade": {
                "value": f"{analytics.highest_grade.grade_value:.{prec}f}",
                "student": analytics.highest_grade.student_name,
                "subject": analytics.highest_grade.subject_code,
            } if analytics.highest_grade else None,
            "lowest_grade": {
                "value": f"{analytics.lowest_grade.grade_value:.{prec}f}",
                "student": analytics.lowest_grade.student_name,
                "subject": analytics.lowest_grade.subject_code,
            } if analytics.lowest_grade else None,
        },
        "summaries": [
            {
                "rank": s.rank,
                "student_id_num": s.student_id_num,
                "student_name": s.student_name,
                "course": s.course,
                "subjects_count": s.subjects_count,
                "total_credits": f"{s.total_credits:.1f}",
                "gwa": f"{s.gwa:.{prec}f}" if s.gwa is not None else None,
                "remarks": s.remarks,
                "status": s.status.value,
            }
            for s in summaries
        ],
    })


@app.route("/api/reports/export", methods=["GET"])
def api_export_csv():
    with get_db_manager().session_scope() as session:
        svc = GradingService(session)
        cfg = svc.get_active_config()
        summaries = svc.get_student_summaries()
        analytics = svc.get_grade_analytics()

    prec = cfg.rounding_precision
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ACADEMIC GRADE REPORT"])
    writer.writerow(["Generated On", datetime.now().strftime("%Y-%m-%d %H:%M")])
    writer.writerow(["Grading System", cfg.name])
    writer.writerow([])
    writer.writerow(["CLASS SUMMARY"])
    writer.writerow(["Metric", "Value", "Student", "Subject"])
    writer.writerow(["Total Students", len(summaries), "", ""])
    if analytics.total_grades > 0:
        writer.writerow(["Passing Students", analytics.passing_students, "", ""])
        writer.writerow(["Failing / Conditional", analytics.failing_students, "", ""])
        writer.writerow(["Class Average", f"{analytics.class_average:.{prec}f}", "", ""])
        if analytics.highest_grade:
            hg = analytics.highest_grade
            writer.writerow([
                "Highest Grade",
                f"{hg.grade_value:.{prec}f}",
                hg.student_name,
                f"{hg.subject_code} - {hg.subject_name}",
            ])
        if analytics.lowest_grade:
            lg = analytics.lowest_grade
            writer.writerow([
                "Lowest Grade",
                f"{lg.grade_value:.{prec}f}",
                lg.student_name,
                f"{lg.subject_code} - {lg.subject_name}",
            ])
    writer.writerow([])
    writer.writerow(["STUDENT ACADEMIC RECORDS & RANKINGS"])
    writer.writerow([
        "Rank", "Student ID", "Student Name", "Course",
        "Subjects Graded", "Total Credits", "GWA", "Remarks", "Academic Status",
    ])
    for s in summaries:
        writer.writerow([
            s.rank if s.rank else "-",
            s.student_id_num,
            s.student_name,
            s.course,
            s.subjects_count,
            f"{s.total_credits:.1f}",
            f"{s.gwa:.{prec}f}" if s.gwa is not None else "-",
            s.remarks,
            s.status.value,
        ])

    csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
    return Response(
        csv_bytes,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=academic_report.csv"},
    )


@app.route("/api/settings", methods=["GET"])
def api_get_settings():
    with get_db_manager().session_scope() as session:
        configs = GradingService(session).get_all_configs()
    return jsonify([_serialize_config(c) for c in configs])


@app.route("/api/settings/activate", methods=["POST"])
def api_activate_setting():
    data = request.get_json(force=True) or {}
    try:
        with get_db_manager().session_scope() as session:
            cfg = GradingService(session).set_active_config(int(data["config_id"]))
            result = _serialize_config(cfg)
            result["state"] = _export_full_state(session)
        return jsonify(result)
    except (NotFoundError, KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/settings/thresholds", methods=["POST"])
def api_update_thresholds():
    data = request.get_json(force=True) or {}
    try:
        passing = Decimal(str(data["passing_grade"]))
        cond = Decimal(str(data["conditional_grade"])) if data.get("conditional_grade") is not None else None
        with get_db_manager().session_scope() as session:
            svc = GradingService(session)
            cfg = svc.update_passing_grade(int(data["config_id"]), passing, cond)
            result = _serialize_config(cfg)
            result["state"] = _export_full_state(session)
        return jsonify(result)
    except (ValidationError, NotFoundError, KeyError, ValueError, InvalidOperation) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/grade-remarks", methods=["GET"])
def api_grade_remarks():
    val_str = request.args.get("value", "")
    try:
        val = Decimal(val_str)
        with get_db_manager().session_scope() as session:
            cfg = GradingService(session).get_active_config()
            remark = describe_grade(val, cfg.grading_mode, cfg.passing_grade, cfg.conditional_grade)
        return jsonify({"remark": remark})
    except InvalidOperation:
        return jsonify({"remark": ""})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
