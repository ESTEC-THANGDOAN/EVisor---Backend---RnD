from datetime import datetime


def QMSX_View_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        conditions = []
        params = []

        if getattr(input, "filter_result", None) is not None:
            conditions.append('"result" = %s')
            params.append(input.filter_result)

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"""
            SELECT "id", "inspection_code", "product_name", "reference_order",
                   "inspection_date", "inspector", "qty_checked", "qty_passed",
                   "qty_failed", "result", "notes", "owner", "created_at", "updated_at"
            FROM "QMSX_Inspection"
            {where}
            ORDER BY "created_at" DESC
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()
        data = []
        for row in rows:
            data.append({
                "id":               row[0],
                "inspection_code":  row[1],
                "product_name":     row[2],
                "reference_order":  row[3],
                "inspection_date":  row[4].isoformat() if row[4] else None,
                "inspector":        row[5],
                "qty_checked":      row[6],
                "qty_passed":       row[7],
                "qty_failed":       row[8],
                "result":           row[9],
                "notes":            row[10],
                "owner":            row[11],
                "created_at":       row[12].isoformat() if row[12] else None,
                "updated_at":       row[13].isoformat() if row[13] else None,
            })
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def QMSX_Dashboard_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*), SUM("qty_checked"), SUM("qty_passed"), SUM("qty_failed") FROM "QMSX_Inspection"')
        row = cursor.fetchone()
        total = row[0] or 0
        qty_checked = row[1] or 0
        qty_passed = row[2] or 0
        qty_failed = row[3] or 0

        cursor.execute('SELECT "result", COUNT(*) FROM "QMSX_Inspection" GROUP BY "result"')
        by_result = {r[0]: r[1] for r in cursor.fetchall()}

        pass_rate = round(qty_passed / qty_checked * 100, 1) if qty_checked > 0 else 0

        return {
            "status": "success",
            "data": {
                "total":       total,
                "pending":     by_result.get(0, 0),
                "passed":      by_result.get(1, 0),
                "failed":      by_result.get(2, 0),
                "qty_checked": qty_checked,
                "qty_passed":  qty_passed,
                "qty_failed":  qty_failed,
                "pass_rate":   pass_rate,
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


def QMSX_DML_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        action = input.dml_action.lower()
        form = input.form
        now = datetime.now()

        if action == "insert":
            cursor.execute('SELECT 1 FROM "QMSX_Inspection" WHERE "inspection_code" = %s', (form.inspection_code,))
            if cursor.fetchone():
                return {"status": "error", "message": f"Mã phiếu '{form.inspection_code}' đã tồn tại."}

            qty_checked = getattr(form, "qty_checked", 0) or 0
            qty_passed = getattr(form, "qty_passed", 0) or 0
            qty_failed = qty_checked - qty_passed
            result = getattr(form, "result", 0)

            cursor.execute(
                """
                INSERT INTO "QMSX_Inspection"
                    ("inspection_code", "product_name", "reference_order", "inspection_date",
                     "inspector", "qty_checked", "qty_passed", "qty_failed",
                     "result", "notes", "owner", "created_at", "updated_at")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    form.inspection_code,
                    form.product_name,
                    getattr(form, "reference_order", None),
                    getattr(form, "inspection_date", None),
                    getattr(form, "inspector", None),
                    qty_checked,
                    qty_passed,
                    qty_failed,
                    result,
                    getattr(form, "notes", None),
                    input.owner,
                    now, now,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Tạo phiếu kiểm tra thành công!"}

        elif action == "update":
            qty_checked = getattr(form, "qty_checked", 0) or 0
            qty_passed = getattr(form, "qty_passed", 0) or 0
            qty_failed = qty_checked - qty_passed
            cursor.execute(
                """
                UPDATE "QMSX_Inspection"
                SET "product_name"    = %s,
                    "reference_order" = %s,
                    "inspection_date" = %s,
                    "inspector"       = %s,
                    "qty_checked"     = %s,
                    "qty_passed"      = %s,
                    "qty_failed"      = %s,
                    "result"          = %s,
                    "notes"           = %s,
                    "updated_at"      = %s
                WHERE "id" = %s
                """,
                (
                    form.product_name,
                    getattr(form, "reference_order", None),
                    getattr(form, "inspection_date", None),
                    getattr(form, "inspector", None),
                    qty_checked,
                    qty_passed,
                    qty_failed,
                    getattr(form, "result", 0),
                    getattr(form, "notes", None),
                    now,
                    form.id,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Cập nhật phiếu kiểm tra thành công!"}

        elif action == "delete":
            cursor.execute('DELETE FROM "QMSX_Inspection" WHERE "id" = %s', (form.id,))
            conn.commit()
            return {"status": "success", "message": "Xóa phiếu kiểm tra thành công!"}

        else:
            return {"status": "error", "message": f"dml_action không hợp lệ: {action}"}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()
