import bcrypt
from datetime import datetime


def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def _verify_password(plain: str, hashed: str) -> bool:
    # Hỗ trợ cả mật khẩu plain text cũ lẫn bcrypt mới
    if hashed.startswith("$2b$") or hashed.startswith("$2a$"):
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    return plain == hashed


# ── View ─────────────────────────────────────────────────────────────────────

def UserManagement_View_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()

        conditions = []
        params = []

        if getattr(input, "filter_role_id", None) is not None:
            conditions.append('"role_id" = %s')
            params.append(input.filter_role_id)

        if getattr(input, "filter_department_id", None) is not None:
            conditions.append('"department_id" = %s')
            params.append(input.filter_department_id)

        if getattr(input, "filter_is_active", None) is not None:
            conditions.append('"is_active" = %s')
            params.append(input.filter_is_active)

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

        query = f"""
            SELECT "user_id", "full_name", "username", "phone_number", "ext",
                   "email", "avatar", "role_id", "department_id", "factory_id",
                   "language_id", "is_active", "created_at", "updated_at", "last_active_at"
            FROM "User"
            {where}
            ORDER BY "user_id" ASC
        """
        cursor.execute(query, params)
        rows = cursor.fetchall()

        data = []
        for row in rows:
            data.append({
                "user_id":        row[0],
                "full_name":      row[1],
                "username":       row[2],
                "phone_number":   row[3],
                "ext":            row[4],
                "email":          row[5],
                "avatar":         row[6],
                "role_id":        row[7],
                "department_id":  row[8],
                "factory_id":     row[9],
                "language_id":    row[10],
                "is_active":      row[11],
                "created_at":     row[12],
                "updated_at":     row[13],
                "last_active_at": row[14],
            })

        return {"status": "success", "data": data}

    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


# ── DML ──────────────────────────────────────────────────────────────────────

def UserManagement_DML_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()
        action = input.dml_action.lower()
        form = input.form

        if action == "insert":
            # Kiểm tra username đã tồn tại chưa
            cursor.execute('SELECT 1 FROM "User" WHERE "username" = %s', (form.username,))
            if cursor.fetchone():
                return {"status": "error", "message": f"Username '{form.username}' đã tồn tại."}

            hashed_pw = _hash_password(form.password)
            now = datetime.now()

            cursor.execute(
                """
                INSERT INTO "User"
                    ("user_id", "username", "password", "full_name", "email",
                     "phone_number", "ext", "avatar", "role_id", "department_id",
                     "factory_id", "language_id", "is_active", "created_at", "updated_at")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    form.user_id,
                    form.username,
                    hashed_pw,
                    form.full_name,
                    getattr(form, "email", None),
                    getattr(form, "phone_number", None),
                    getattr(form, "ext", None),
                    getattr(form, "avatar", None),
                    form.role_id,
                    form.department_id,
                    getattr(form, "factory_id", None),
                    getattr(form, "language_id", 1),
                    True,
                    now,
                    now,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Thêm người dùng thành công!"}

        elif action == "update":
            now = datetime.now()
            cursor.execute(
                """
                UPDATE "User"
                SET "full_name"     = %s,
                    "email"         = %s,
                    "phone_number"  = %s,
                    "ext"           = %s,
                    "role_id"       = %s,
                    "department_id" = %s,
                    "factory_id"    = %s,
                    "language_id"   = %s,
                    "updated_at"    = %s
                WHERE "user_id" = %s
                """,
                (
                    form.full_name,
                    getattr(form, "email", None),
                    getattr(form, "phone_number", None),
                    getattr(form, "ext", None),
                    form.role_id,
                    form.department_id,
                    getattr(form, "factory_id", None),
                    getattr(form, "language_id", 1),
                    now,
                    form.user_id,
                ),
            )
            conn.commit()
            return {"status": "success", "message": "Cập nhật người dùng thành công!"}

        elif action == "delete":
            # Xóa session trước, sau đó xóa user
            cursor.execute('DELETE FROM "Session" WHERE "user_id" = %s', (form.user_id,))
            cursor.execute('DELETE FROM "User" WHERE "user_id" = %s', (form.user_id,))
            conn.commit()
            return {"status": "success", "message": "Xóa người dùng thành công!"}

        else:
            return {"status": "error", "message": f"dml_action không hợp lệ: {action}"}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


# ── Reset password ────────────────────────────────────────────────────────────

def UserManagement_ResetPassword_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()

        cursor.execute('SELECT 1 FROM "User" WHERE "user_id" = %s', (input.user_id,))
        if not cursor.fetchone():
            return {"status": "error", "message": "Người dùng không tồn tại."}

        hashed_pw = _hash_password(input.new_password)
        cursor.execute(
            'UPDATE "User" SET "password" = %s, "updated_at" = %s WHERE "user_id" = %s',
            (hashed_pw, datetime.now(), input.user_id),
        )
        # Hủy toàn bộ session hiện tại của user
        cursor.execute('DELETE FROM "Session" WHERE "user_id" = %s', (input.user_id,))
        conn.commit()
        return {"status": "success", "message": "Đặt lại mật khẩu thành công!"}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()


# ── Toggle active ─────────────────────────────────────────────────────────────

def UserManagement_ToggleActive_function(conn, input):
    cursor = None
    try:
        cursor = conn.cursor()

        cursor.execute('SELECT "is_active" FROM "User" WHERE "user_id" = %s', (input.user_id,))
        row = cursor.fetchone()
        if not row:
            return {"status": "error", "message": "Người dùng không tồn tại."}

        new_status = not row[0]
        cursor.execute(
            'UPDATE "User" SET "is_active" = %s, "updated_at" = %s WHERE "user_id" = %s',
            (new_status, datetime.now(), input.user_id),
        )

        # Nếu vô hiệu hóa → hủy session
        if not new_status:
            cursor.execute('DELETE FROM "Session" WHERE "user_id" = %s', (input.user_id,))

        conn.commit()
        action_label = "Kích hoạt" if new_status else "Vô hiệu hóa"
        return {"status": "success", "message": f"{action_label} tài khoản thành công!", "is_active": new_status}

    except Exception as e:
        if conn:
            conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()
