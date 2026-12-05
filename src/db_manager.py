import os
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("SUPABASE_DB_URL")

def get_connection():
    return psycopg.connect(DB_URL)

def init_and_upload_data():
    """테이블 생성 및 전처리된 3개 CSV 데이터를 Supabase에 적재"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            # 1. 기존 테이블 초기화 후 생성
            cur.execute("""
                DROP TABLE IF EXISTS yearly_language CASCADE;
                CREATE TABLE yearly_language (
                    id SERIAL PRIMARY KEY,
                    year INT NOT NULL,
                    language VARCHAR(50) NOT NULL,
                    respondent_count INT,
                    total_respondents INT,
                    usage_rate NUMERIC(5, 2)
                );

                DROP TABLE IF EXISTS role_language CASCADE;
                CREATE TABLE role_language (
                    id SERIAL PRIMARY KEY,
                    year INT NOT NULL,
                    role VARCHAR(100) NOT NULL,
                    language VARCHAR(50) NOT NULL,
                    respondent_count INT,
                    role_total INT,
                    usage_rate NUMERIC(5, 2)
                );

                DROP TABLE IF EXISTS text_clusters CASCADE;
                CREATE TABLE text_clusters (
                    doc_id INT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT,
                    umap_x DOUBLE PRECISION,
                    umap_y DOUBLE PRECISION,
                    cluster_id INT,
                    cluster_label VARCHAR(150)
                );
            """)

            # 2. CSV 데이터 적재
            df_yearly = pd.read_csv("data/processed_yearly_language.csv")
            cur.executemany(
                """INSERT INTO yearly_language (year, language, respondent_count, total_respondents, usage_rate)
                   VALUES (%s, %s, %s, %s, %s)""",
                df_yearly[["year", "language", "respondent_count", "total_respondents", "usage_rate"]].values.tolist()
            )

            df_role = pd.read_csv("data/processed_role_language.csv")
            cur.executemany(
                """INSERT INTO role_language (year, role, language, respondent_count, role_total, usage_rate)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                df_role[["year", "role", "language", "respondent_count", "role_total", "usage_rate"]].values.tolist()
            )

            df_text = pd.read_csv("data/processed_text_clusters.csv")
            cur.executemany(
                """INSERT INTO text_clusters (doc_id, title, summary, umap_x, umap_y, cluster_id, cluster_label)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                df_text[["doc_id", "title", "summary", "umap_x", "umap_y", "cluster_id", "cluster_label"]].values.tolist()
            )
        conn.commit()
    print("Supabase 테이블 생성 및 3개 CSV 데이터 적재 완료!")

# --- NiceGUI 대시보드에서 호출할 SQL 조회 함수 ---
def fetch_yearly_trends() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql("SELECT year, language, usage_rate, respondent_count FROM yearly_language ORDER BY year, usage_rate DESC", conn)

def fetch_role_languages(year: int, role: str) -> pd.DataFrame:
    query = """
        SELECT language, usage_rate, respondent_count, role_total
        FROM role_language
        WHERE year = %s AND role = %s
        ORDER BY usage_rate DESC
    """
    with get_connection() as conn:
        return pd.read_sql(query, conn, params=(year, role))

def fetch_available_filters():
    with get_connection() as conn:
        years = pd.read_sql("SELECT DISTINCT year FROM role_language ORDER BY year DESC", conn)["year"].tolist()
        roles = pd.read_sql("SELECT DISTINCT role FROM role_language ORDER BY role", conn)["role"].tolist()
    return years, roles

def fetch_text_clusters() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql("SELECT doc_id, title, summary, umap_x, umap_y, cluster_id, cluster_label FROM text_clusters ORDER BY doc_id", conn)

if __name__ == "__main__":
    init_and_upload_data()