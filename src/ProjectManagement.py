from datetime import datetime


def PMSX_View_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        conditions = []
        params = []

        if getattr(input, "filter_status", None) is not None:
            conditions.append('"status" = %s')
            params.append(input.filter_status)

        if getattr(input, "filter_department_id", None) is not None:
            conditions.append('"department_id" = %s')
            params.append(input.filter_department_id)

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"""
            SELECT "id", "project_code", "project_name", "client",
                   "start_date", "end_date", "budget", "status",
                   "progress", "manager", "department_id", "notes",
                   "owner", "created_at", "updated_at"
            FROM "PMSX_Project"
            {where}
            ORDER BY "created_at" DESC
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()
        data = []
        for row in rows:
            data.append({
                "id":            row[0],
                "project_code":  row[1],
                "project_name":  row[2],
                "client":        row[3],
                "start_date":    row[4].isoformat() if row[4] else None,
                "end_date":      row[5].isoformat() if row[5] else None,
                "budget":        float(row[6]) if row[6] is not None else 0,
                "status":        row[7],
                "progress":      row[8],
                "manager":       row[9],
                "department_id": row[10],
                "notes":         row[11],
                "owner":         row[12],
                "created_at":    row[13].isoformat() if row[13] else None,
                "updated_at":    row[14].isoformat() if row[14] else None,
            })
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def PMSX_Dashboard_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*), AVG("progress") FROM "PMSX_Project"')
        row = cursor.fetchone()
        total = row[0] or 0
        avg_progress = round(float(row[1]), 1) if row[1] is not None else 0

        cursor.execute('SELECT "status", COUNT(*) FROM "PMSX_Project" GROUP BY "status"')
        by_status = {r[0]: r[1] for r in cursor.fetchall()}

        return {
            "status": "success",
            "data": {
                "total":        total,
                "planning":     by_status.get(0, 0),
                "active":       by_status.get(1, 0),
                "completed":    by_status.get(2, 0),
                "on_hold":      by_status.get(3, 0),
                "cancelled":    by_status.get(4, 0),
                "avg_progress": avg_progress,
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def PMSX_DML_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        action = input.dml_action.lower()
        form = input.form
        now = datetime.now()

        if action == "insert":
            cursor.execute('SELECT 1 FROM "PMSX_Project" WHERE "project_code" = %s', (form.project_code,))
            if cursor.fetchone():
                return {"status": "error", "message": f"Mã dự án '{form.project_code}' đã tồn tại."}
            cursor.execute(
                """
                INSERT INTO "PMSX_Project"
                    ("project_code", "project_name", "client", "start_date", "end_date",
                     "budget", "status", "progress", "manager", "department_id",
                     "notes", "owner", "created_at", "updated_at")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    form.project_code,
                    form.project_name,
                    getattr(form, "client", None),
                    getattr(form, "start_date", None),
                    getattr(form, "end_date", None),
                    getattr(form, "budget", 0),
                    getattr(form, "status", 0),
                    getattr(form, "progress", 0),
                    getattr(form, "manager", None),
                    getattr(form, "department_id", None),
                    getattr(form, "notes", None),
                    input.owner,
                    now, now,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Tạo dự án thành công!"}

        elif action == "update":
            cursor.execute(
                """
                UPDATE "PMSX_Project"
                SET "project_name"  = %s,
                    "client"        = %s,
                    "start_date"    = %s,
                    "end_date"      = %s,
                    "budget"        = %s,
                    "status"        = %s,
                    "progress"      = %s,
                    "manager"       = %s,
                    "department_id" = %s,
                    "notes"         = %s,
                    "updated_at"    = %s
                WHERE "id" = %s
                """,
                (
                    form.project_name,
                    getattr(form, "client", None),
                    getattr(form, "start_date", None),
                    getattr(form, "end_date", None),
                    getattr(form, "budget", 0),
                    getattr(form, "status", 0),
                    getattr(form, "progress", 0),
                    getattr(form, "manager", None),
                    getattr(form, "department_id", None),
                    getattr(form, "notes", None),
                    now,
                    form.id,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Cập nhật dự án thành công!"}

        elif action == "delete":
            cursor.execute('DELETE FROM "PMSX_Project" WHERE "id" = %s', (form.id,))
            conn.commit()
            return {"status": "success", "message": "Xóa dự án thành công!"}

        else:
            return {"status": "error", "message": f"dml_action không hợp lệ: {action}"}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()
