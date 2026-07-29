import os

import pymysql
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for

load_dotenv()

app = Flask(__name__)


def get_db_connection():
    """MySQL 데이터베이스 연결을 생성합니다."""
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


@app.route("/")
def home():
    keyword = request.args.get("keyword", "").strip()
    status = request.args.get("status", "").strip()

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            # 전체 자산, 사용 중, 수리 중 개수
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(status = '사용중'), 0) AS in_use,
                    COALESCE(SUM(status = '수리중'), 0) AS repairing
                FROM assets
                """
            )
            asset_counts = cursor.fetchone()

            # 접수 상태인 장애 개수
            cursor.execute(
                """
                SELECT COUNT(*) AS issue_count
                FROM repair_history
                WHERE status = '접수'
                """
            )
            issue_result = cursor.fetchone()

            # 자산 종류별 통계
            cursor.execute(
                """
                SELECT
                    asset_type,
                    COUNT(*) AS count
                FROM assets
                GROUP BY asset_type
                ORDER BY count DESC, asset_type
                """
            )
            asset_type_rows = cursor.fetchall()

            asset_type_labels = [
                row["asset_type"] for row in asset_type_rows
            ]
            asset_type_values = [
                row["count"] for row in asset_type_rows
            ]

            # 자산 상태별 통계
            cursor.execute(
                """
                SELECT
                    status,
                    COUNT(*) AS count
                FROM assets
                GROUP BY status
                ORDER BY count DESC, status
                """
            )
            asset_status_rows = cursor.fetchall()

            asset_status_labels = [
                row["status"] for row in asset_status_rows
            ]
            asset_status_values = [
                row["count"] for row in asset_status_rows
            ]

            # 장애 처리 상태별 통계
            cursor.execute(
                """
                SELECT
                    status,
                    COUNT(*) AS count
                FROM repair_history
                GROUP BY status
                ORDER BY
                    CASE status
                        WHEN '접수' THEN 1
                        WHEN '진행중' THEN 2
                        WHEN '완료' THEN 3
                        ELSE 4
                    END
                """
            )
            repair_status_rows = cursor.fetchall()

            repair_status_labels = [
                row["status"] for row in repair_status_rows
            ]
            repair_status_values = [
                row["count"] for row in repair_status_rows
            ]

            # 최근 장애 이력 5건
            cursor.execute(
                """
                SELECT
                    r.id,
                    r.issue_title,
                    r.status,
                    r.requested_at,
                    a.asset_code,
                    a.asset_name
                FROM repair_history AS r
                INNER JOIN assets AS a
                    ON r.asset_id = a.id
                ORDER BY r.id DESC
                LIMIT 5
                """
            )
            recent_repairs = cursor.fetchall()

            # 검색 및 필터 조건 생성
            conditions = []
            parameters = []

            if keyword:
                search_keyword = f"%{keyword}%"

                conditions.append(
                    """
                    (
                        a.asset_code LIKE %s
                        OR a.asset_type LIKE %s
                        OR a.asset_name LIKE %s
                        OR a.manufacturer LIKE %s
                        OR a.user_name LIKE %s
                        OR d.name LIKE %s
                    )
                    """
                )

                parameters.extend(
                    [
                        search_keyword,
                        search_keyword,
                        search_keyword,
                        search_keyword,
                        search_keyword,
                        search_keyword,
                    ]
                )

            if status:
                conditions.append("a.status = %s")
                parameters.append(status)

            where_clause = ""

            if conditions:
                where_clause = "WHERE " + " AND ".join(conditions)

            # 검색 및 필터가 적용된 자산 목록
            asset_query = f"""
                SELECT
                    a.id,
                    a.asset_code,
                    a.asset_type,
                    a.asset_name,
                    a.manufacturer,
                    a.user_name,
                    a.status,
                    d.name AS department_name
                FROM assets AS a
                LEFT JOIN departments AS d
                    ON a.department_id = d.id
                {where_clause}
                ORDER BY a.id DESC
                LIMIT 100
            """

            cursor.execute(asset_query, parameters)
            assets = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "index.html",
        total_assets=asset_counts["total"],
        in_use_assets=asset_counts["in_use"],
        repairing_assets=asset_counts["repairing"],
        issue_count=issue_result["issue_count"],
        assets=assets,
        keyword=keyword,
        selected_status=status,
        asset_type_labels=asset_type_labels,
        asset_type_values=asset_type_values,
        asset_status_labels=asset_status_labels,
        asset_status_values=asset_status_values,
        repair_status_labels=repair_status_labels,
        repair_status_values=repair_status_values,
        recent_repairs=recent_repairs,
    )


@app.route("/repairs")
def repair_list():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    r.id,
                    r.asset_id,
                    r.issue_title,
                    r.issue_detail,
                    r.status,
                    r.requested_at,
                    r.completed_at,
                    a.asset_code,
                    a.asset_name,
                    a.asset_type
                FROM repair_history AS r
                INNER JOIN assets AS a
                    ON r.asset_id = a.id
                ORDER BY r.id DESC
                """
            )
            repairs = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "repair_list.html",
        repairs=repairs,
    )

@app.route("/repairs/new", methods=["GET", "POST"])
def create_repair():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            if request.method == "POST":
                asset_id = request.form["asset_id"]
                issue_title = request.form["issue_title"].strip()
                issue_detail = request.form.get("issue_detail", "").strip()
                status = request.form["status"]

                cursor.execute(
                    """
                    INSERT INTO repair_history (
                        asset_id,
                        issue_title,
                        issue_detail,
                        status
                    )
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        asset_id,
                        issue_title,
                        issue_detail,
                        status,
                    ),
                )

                if status in ["접수", "진행중"]:
                    cursor.execute(
                        """
                        UPDATE assets
                        SET status = '수리중'
                        WHERE id = %s
                        """,
                        (asset_id,),
                    )

                connection.commit()
                return redirect(url_for("repair_list"))

            cursor.execute(
                """
                SELECT
                    id,
                    asset_code,
                    asset_type,
                    asset_name,
                    status
                FROM assets
                ORDER BY asset_code
                """
            )
            assets = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "repair_form.html",
        assets=assets,
    )

@app.route("/repairs/<int:repair_id>/complete", methods=["POST"])
def complete_repair(repair_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT asset_id
                FROM repair_history
                WHERE id = %s
                """,
                (repair_id,),
            )
            repair = cursor.fetchone()

            if repair is None:
                return "존재하지 않는 장애 이력입니다.", 404

            cursor.execute(
                """
                UPDATE repair_history
                SET
                    status = '완료',
                    completed_at = NOW()
                WHERE id = %s
                """,
                (repair_id,),
            )

            cursor.execute(
                """
                UPDATE assets
                SET status = '사용중'
                WHERE id = %s
                """,
                (repair["asset_id"],),
            )

        connection.commit()

    finally:
        connection.close()

    return redirect(url_for("repair_list"))

@app.route("/repairs/<int:repair_id>/edit", methods=["GET", "POST"])
def edit_repair(repair_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    r.id,
                    r.asset_id,
                    r.issue_title,
                    r.issue_detail,
                    r.status,
                    r.requested_at,
                    r.completed_at,
                    a.asset_code,
                    a.asset_type,
                    a.asset_name
                FROM repair_history r
                JOIN assets a
                    ON r.asset_id = a.id
                WHERE r.id = %s
                """,
                (repair_id,),
            )
            repair = cursor.fetchone()

            if repair is None:
                return "존재하지 않는 장애 이력입니다.", 404

            if request.method == "POST":
                issue_title = request.form["issue_title"].strip()
                issue_detail = request.form.get("issue_detail", "").strip()
                status = request.form["status"]

                if status == "완료":
                    cursor.execute(
                        """
                        UPDATE repair_history
                        SET
                            issue_title = %s,
                            issue_detail = %s,
                            status = %s,
                            completed_at = COALESCE(completed_at, NOW())
                        WHERE id = %s
                        """,
                        (
                            issue_title,
                            issue_detail,
                            status,
                            repair_id,
                        ),
                    )

                    cursor.execute(
                        """
                        UPDATE assets
                        SET status = '사용중'
                        WHERE id = %s
                        """,
                        (repair["asset_id"],),
                    )

                else:
                    cursor.execute(
                        """
                        UPDATE repair_history
                        SET
                            issue_title = %s,
                            issue_detail = %s,
                            status = %s,
                            completed_at = NULL
                        WHERE id = %s
                        """,
                        (
                            issue_title,
                            issue_detail,
                            status,
                            repair_id,
                        ),
                    )

                    cursor.execute(
                        """
                        UPDATE assets
                        SET status = '수리중'
                        WHERE id = %s
                        """,
                        (repair["asset_id"],),
                    )

                connection.commit()
                return redirect(url_for("repair_list"))

    finally:
        connection.close()

    return render_template(
        "repair_edit.html",
        repair=repair,
    )

@app.route("/assets/<int:asset_id>")
def asset_detail(asset_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            # 자산 기본정보 조회
            cursor.execute(
                """
                SELECT
                    a.id,
                    a.asset_code,
                    a.asset_type,
                    a.asset_name,
                    a.manufacturer,
                    a.user_name,
                    a.ip_address,
                    a.status,
                    a.purchase_date,
                    a.note,
                    d.name AS department_name
                FROM assets AS a
                LEFT JOIN departments AS d
                    ON a.department_id = d.id
                WHERE a.id = %s
                """,
                (asset_id,),
            )
            asset = cursor.fetchone()

            if asset is None:
                return "존재하지 않는 자산입니다.", 404

            # 해당 자산의 장애 이력 조회
            cursor.execute(
                """
                SELECT
                    id,
                    issue_title,
                    issue_detail,
                    status,
                    requested_at,
                    completed_at
                FROM repair_history
                WHERE asset_id = %s
                ORDER BY id DESC
                """,
                (asset_id,),
            )
            repair_history = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "asset_detail.html",
        asset=asset,
        repair_history=repair_history,
    )

@app.route("/assets/new", methods=["GET", "POST"])
def create_asset():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            if request.method == "POST":
                asset_code = request.form["asset_code"].strip()
                asset_type = request.form["asset_type"].strip()
                asset_name = request.form["asset_name"].strip()
                manufacturer = request.form.get("manufacturer", "").strip()
                department_id = request.form.get("department_id") or None
                user_name = request.form.get("user_name", "").strip()
                ip_address = request.form.get("ip_address", "").strip()
                status = request.form["status"]
                purchase_date = request.form.get("purchase_date") or None
                note = request.form.get("note", "").strip()

                cursor.execute(
                    """
                    INSERT INTO assets (
                        asset_code,
                        asset_type,
                        asset_name,
                        manufacturer,
                        department_id,
                        user_name,
                        ip_address,
                        status,
                        purchase_date,
                        note
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        asset_code,
                        asset_type,
                        asset_name,
                        manufacturer,
                        department_id,
                        user_name,
                        ip_address,
                        status,
                        purchase_date,
                        note,
                    ),
                )

                connection.commit()
                return redirect(url_for("home"))

            cursor.execute(
                """
                SELECT id, name
                FROM departments
                ORDER BY name
                """
            )
            departments = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "asset_form.html",
        asset=None,
        departments=departments,
        form_mode="create",
    )


@app.route("/assets/<int:asset_id>/delete", methods=["POST"])
def delete_asset(asset_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM assets
                WHERE id = %s
                """,
                (asset_id,),
            )

        connection.commit()

    finally:
        connection.close()

    return redirect(url_for("home"))


@app.route("/assets/<int:asset_id>/edit", methods=["GET", "POST"])
def edit_asset(asset_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            if request.method == "POST":
                asset_code = request.form["asset_code"].strip()
                asset_type = request.form["asset_type"].strip()
                asset_name = request.form["asset_name"].strip()
                manufacturer = request.form.get("manufacturer", "").strip()
                department_id = request.form.get("department_id") or None
                user_name = request.form.get("user_name", "").strip()
                ip_address = request.form.get("ip_address", "").strip()
                status = request.form["status"]
                purchase_date = request.form.get("purchase_date") or None
                note = request.form.get("note", "").strip()

                cursor.execute(
                    """
                    UPDATE assets
                    SET
                        asset_code = %s,
                        asset_type = %s,
                        asset_name = %s,
                        manufacturer = %s,
                        department_id = %s,
                        user_name = %s,
                        ip_address = %s,
                        status = %s,
                        purchase_date = %s,
                        note = %s
                    WHERE id = %s
                    """,
                    (
                        asset_code,
                        asset_type,
                        asset_name,
                        manufacturer,
                        department_id,
                        user_name,
                        ip_address,
                        status,
                        purchase_date,
                        note,
                        asset_id,
                    ),
                )

                connection.commit()
                return redirect(url_for("home"))

            cursor.execute(
                """
                SELECT *
                FROM assets
                WHERE id = %s
                """,
                (asset_id,),
            )
            asset = cursor.fetchone()

            cursor.execute(
                """
                SELECT id, name
                FROM departments
                ORDER BY name
                """
            )
            departments = cursor.fetchall()

    finally:
        connection.close()

    if asset is None:
        return "존재하지 않는 자산입니다.", 404

    return render_template(
        "asset_form.html",
        asset=asset,
        departments=departments,
        form_mode="edit",
    )


if __name__ == "__main__":
    app.run(debug=True)