-- Migration: Thêm bảng cho MMSX, QMSX, PMSX
-- Chạy script này để tạo bảng trên DB đang chạy

-- MMSX: Lệnh sản xuất
CREATE TABLE IF NOT EXISTS "MMSX_WorkOrder" (
    "id"            SERIAL PRIMARY KEY,
    "order_code"    VARCHAR(100) UNIQUE NOT NULL,
    "product_name"  VARCHAR(255) NOT NULL,
    "quantity"      INTEGER NOT NULL DEFAULT 0,
    "unit"          VARCHAR(50) DEFAULT 'cái',
    "planned_start" TIMESTAMP,
    "planned_end"   TIMESTAMP,
    "actual_start"  TIMESTAMP,
    "actual_end"    TIMESTAMP,
    -- 0=Kế hoạch, 1=Đang sản xuất, 2=Hoàn thành, 3=Hủy
    "status"        INTEGER NOT NULL DEFAULT 0,
    "department_id" INTEGER,
    "owner"         VARCHAR(255),
    "notes"         TEXT,
    "created_at"    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    "updated_at"    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- QMSX: Phiếu kiểm tra chất lượng
CREATE TABLE IF NOT EXISTS "QMSX_Inspection" (
    "id"                  SERIAL PRIMARY KEY,
    "inspection_code"     VARCHAR(100) UNIQUE NOT NULL,
    "product_name"        VARCHAR(255) NOT NULL,
    "reference_order"     VARCHAR(100),
    "inspection_date"     TIMESTAMP,
    "inspector"           VARCHAR(255),
    "qty_checked"         INTEGER DEFAULT 0,
    "qty_passed"          INTEGER DEFAULT 0,
    "qty_failed"          INTEGER DEFAULT 0,
    -- 0=Chờ kiểm tra, 1=Đạt, 2=Không đạt
    "result"              INTEGER NOT NULL DEFAULT 0,
    "notes"               TEXT,
    "owner"               VARCHAR(255),
    "created_at"          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    "updated_at"          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- PMSX: Dự án
CREATE TABLE IF NOT EXISTS "PMSX_Project" (
    "id"            SERIAL PRIMARY KEY,
    "project_code"  VARCHAR(100) UNIQUE NOT NULL,
    "project_name"  VARCHAR(255) NOT NULL,
    "client"        VARCHAR(255),
    "start_date"    TIMESTAMP,
    "end_date"      TIMESTAMP,
    "budget"        DECIMAL(15, 2) DEFAULT 0,
    -- 0=Lên kế hoạch, 1=Đang thực hiện, 2=Hoàn thành, 3=Tạm dừng, 4=Hủy
    "status"        INTEGER NOT NULL DEFAULT 0,
    "progress"      INTEGER DEFAULT 0,
    "manager"       VARCHAR(255),
    "department_id" INTEGER,
    "notes"         TEXT,
    "owner"         VARCHAR(255),
    "created_at"    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    "updated_at"    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
