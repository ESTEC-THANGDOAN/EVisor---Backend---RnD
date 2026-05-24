from datetime import datetime


def MMSX_View_function(conn, input):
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
            SELECT "id", "order_code", "product_name", "quantity", "unit",
                   "planned_start", "planned_end", "actual_start", "actual_end",
                   "status", "department_id", "owner", "notes", "created_at", "updated_at"
            FROM "MMSX_WorkOrder"
            {where}
            ORDER BY "created_at" DESC
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()
        data = []
        for row in rows:
            data.append({
                "id":            row[0],
                "order_code":    row[1],
                "product_name":  row[2],
                "quantity":      row[3],
                "unit":          row[4],
                "planned_start": row[5].isoformat() if row[5] else None,
                "planned_end":   row[6].isoformat() if row[6] else None,
                "actual_start":  row[7].isoformat() if row[7] else None,
                "actual_end":    row[8].isoformat() if row[8] else None,
                "status":        row[9],
                "department_id": row[10],
                "owner":         row[11],
                "notes":         row[12],
                "created_at":    row[13].isoformat() if row[13] else None,
                "updated_at":    row[14].isoformat() if row[14] else None,
            })
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def MMSX_Dashboard_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM "MMSX_WorkOrder"')
        total = cursor.fetchone()[0]

        cursor.execute('SELECT "status", COUNT(*) FROM "MMSX_WorkOrder" GROUP BY "status"')
        by_status = {row[0]: row[1] for row in cursor.fetchall()}

        completed = by_status.get(2, 0)
        completion_rate = round(completed / total * 100, 1) if total > 0 else 0

        return {
            "status": "success",
            "data": {
                "total":           total,
                "planned":         by_status.get(0, 0),
                "in_progress":     by_status.get(1, 0),
                "completed":       completed,
                "cancelled":       by_status.get(3, 0),
                "completion_rate": completion_rate,
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def MMSX_DML_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        action = input.dml_action.lower()
        form = input.form
        now = datetime.now()

        if action == "insert":
            cursor.execute('SELECT 1 FROM "MMSX_WorkOrder" WHERE "order_code" = %s', (form.order_code,))
            if cursor.fetchone():
                return {"status": "error", "message": f"Mã lệnh '{form.order_code}' đã tồn tại."}
            cursor.execute(
                """
                INSERT INTO "MMSX_WorkOrder"
                    ("order_code", "product_name", "quantity", "unit",
                     "planned_start", "planned_end", "status", "department_id",
                     "owner", "notes", "created_at", "updated_at")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    form.order_code,
                    form.product_name,
                    getattr(form, "quantity", 0),
                    getattr(form, "unit", "cái"),
                    getattr(form, "planned_start", None),
                    getattr(form, "planned_end", None),
                    getattr(form, "status", 0),
                    getattr(form, "department_id", None),
                    input.owner,
                    getattr(form, "notes", None),
                    now, now,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Tạo lệnh sản xuất thành công!"}

        elif action == "update":
            cursor.execute(
                """
                UPDATE "MMSX_WorkOrder"
                SET "product_name"  = %s,
                    "quantity"      = %s,
                    "unit"          = %s,
                    "planned_start" = %s,
                    "planned_end"   = %s,
                    "actual_start"  = %s,
                    "actual_end"    = %s,
                    "status"        = %s,
                    "department_id" = %s,
                    "notes"         = %s,
                    "updated_at"    = %s
                WHERE "id" = %s
                """,
                (
                    form.product_name,
                    getattr(form, "quantity", 0),
                    getattr(form, "unit", "cái"),
                    getattr(form, "planned_start", None),
                    getattr(form, "planned_end", None),
                    getattr(form, "actual_start", None),
                    getattr(form, "actual_end", None),
                    getattr(form, "status", 0),
                    getattr(form, "department_id", None),
                    getattr(form, "notes", None),
                    now,
                    form.id,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Cập nhật lệnh sản xuất thành công!"}

        elif action == "delete":
            cursor.execute('DELETE FROM "MMSX_WorkOrder" WHERE "id" = %s', (form.id,))
            conn.commit()
            return {"status": "success", "message": "Xóa lệnh sản xuất thành công!"}

        else:
            return {"status": "error", "message": f"dml_action không hợp lệ: {action}"}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()
