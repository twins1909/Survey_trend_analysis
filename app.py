import re
from nicegui import ui
import plotly.express as px
from src.db_manager import (
    fetch_yearly_trends,
    fetch_role_languages,
    fetch_available_filters,
    fetch_text_clusters,
)

# 1. Supabase DB 데이터 로드
df_yearly = fetch_yearly_trends()
years, roles = fetch_available_filters()
df_clusters = fetch_text_clusters()

# 읽기 쉬운 AI 주제 그룹명 변환
def make_friendly_label(raw_label: str) -> str:
    match = re.match(r"Cluster\s*(\d+)\s*\((.*?)\)", str(raw_label))
    if match:
        group_num = int(match.group(1)) + 1
        words = [w.strip() for w in match.group(2).split(",")]
        clean_words = [w for w in words if not w.endswith(("의", "를", "을", "은", "는", "이", "가"))]
        display_words = ", ".join(clean_words if clean_words else words)
        return f"주제 {group_num} · {display_words}"
    return str(raw_label)

if not df_clusters.empty:
    df_clusters["friendly_group"] = df_clusters["cluster_label"].apply(make_friendly_label)
else:
    df_clusters["friendly_group"] = []

# 섹션 02용 5개년 핵심 변화 수치 자동 계산
min_yr = min(years) if years else 2022
max_yr = max(years) if years else 2026
top_lang_max_yr = "-"
top_rate_max_yr = 0.0
py_diff_text = "-"
rust_diff_text = "-"

if not df_yearly.empty:
    df_max = df_yearly[df_yearly["year"] == max_yr].sort_values("usage_rate", ascending=False)
    if not df_max.empty:
        top_lang_max_yr = df_max.iloc[0]["language"]
        top_rate_max_yr = float(df_max.iloc[0]["usage_rate"])

    py_df = df_yearly[df_yearly["language"] == "Python"].set_index("year")["usage_rate"]
    if min_yr in py_df.index and max_yr in py_df.index:
        diff = float(py_df[max_yr] - py_df[min_yr])
        py_diff_text = f"{diff:+.1f}%p"

    rust_df = df_yearly[df_yearly["language"] == "Rust"].set_index("year")["usage_rate"]
    if min_yr in rust_df.index and max_yr in rust_df.index:
        diff_r = float(rust_df[max_yr] - rust_df[min_yr])
        rust_diff_text = f"{diff_r:+.1f}%p"

# 페이지 기본 스타일 (공식 사이트의 따뜻한 오프화이트 캔버스)
ui.page_title("2026 Developer Survey & AI Trend Report")
ui.colors(primary="#18181b", secondary="#52525b", accent="#facc15")
ui.query("body").style(
    "background-color: #f1f0ec; color: #18181b; "
    "font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif; margin: 0;"
)

# 2. 상단 슬림 내비게이션 바 (섹션 점프 이동)
with ui.header().classes("bg-[#f1f0ec]/95 backdrop-blur border-b border-zinc-300 text-zinc-900 px-6 py-3"):
    with ui.row().classes("w-full max-w-6xl mx-auto items-center justify-between"):
        with ui.row().classes("items-center gap-2.5"):
            ui.label("DEV SURVEY").classes("bg-yellow-400 text-zinc-950 font-black text-xs px-2 py-0.5 tracking-wider")
            ui.label("개발자 기술 트렌드 & AI 문서 분석 리포트").classes("text-sm font-extrabold tracking-tight")

        with ui.row().classes("items-center gap-1 sm:gap-3"):
            ui.button(
                "01 직무별 점유율",
                on_click=lambda: ui.run_javascript("document.getElementById('sec-role').scrollIntoView({behavior: 'smooth'})"),
            ).props("flat dense no-caps").classes("text-xs font-bold text-zinc-700 hover:text-zinc-950 px-2")
            ui.button(
                "02 5개년 추이",
                on_click=lambda: ui.run_javascript("document.getElementById('sec-trend').scrollIntoView({behavior: 'smooth'})"),
            ).props("flat dense no-caps").classes("text-xs font-bold text-zinc-700 hover:text-zinc-950 px-2")
            ui.button(
                "03 AI 문서 군집화",
                on_click=lambda: ui.run_javascript("document.getElementById('sec-ai').scrollIntoView({behavior: 'smooth'})"),
            ).props("flat dense no-caps").classes("text-xs font-bold text-zinc-700 hover:text-zinc-950 px-2")

# ==============================================================================
# [HERO 영역] 틀에 박힌 박스 없이 큰 타이포그래피와 여백으로 시작하는 리포트 인트로
# ==============================================================================
with ui.column().classes("w-full max-w-6xl mx-auto px-6 pt-12 pb-14 gap-8"):
    with ui.column().classes("gap-3 max-w-3xl"):
        ui.label("DATA & AI PORTFOLIO REPORT").classes("text-xs font-extrabold tracking-widest text-zinc-500")
        with ui.row().classes("items-center gap-3 flex-wrap"):
            ui.label("Developers &").classes("text-4xl sm:text-5xl font-black tracking-tight text-zinc-950")
            ui.label("Technology").classes("bg-yellow-400 text-zinc-950 text-4xl sm:text-5xl font-black px-3 py-0.5 tracking-tight")
        ui.label(
            "최근 5개년(2022–2026) Stack Overflow 글로벌 개발자 설문 데이터와 "
            "KoBigBird 한국어 AI 모델이 분석한 최신 기술 아티클을 한 페이지의 인터랙티브 리포트로 엮었습니다."
        ).classes("text-base text-zinc-700 leading-relaxed mt-2")

    # 박스 테두리 대신 얇은 구분선과 큰 숫자로 보여주는 핵심 요약 지표
    with ui.row().classes("w-full border-t border-b border-zinc-300 py-6 grid grid-cols-2 sm:grid-cols-4 gap-6"):
        with ui.column().classes("gap-0.5"):
            ui.label(f"{min_yr}–{max_yr}").classes("text-3xl font-black text-zinc-950")
            ui.label("글로벌 설문 분석 기간 (5개년)").classes("text-xs font-medium text-zinc-600")
        with ui.column().classes("gap-0.5"):
            ui.label("8 Languages").classes("text-3xl font-black text-zinc-950")
            ui.label("7개 핵심 개발 직무별 교차 비교").classes("text-xs font-medium text-zinc-600")
        with ui.column().classes("gap-0.5"):
            ui.label(f"{len(df_clusters)} Articles").classes("text-3xl font-black text-zinc-950")
            ui.label("KoBigBird 768차원 문맥 임베딩").classes("text-xs font-medium text-zinc-600")
        with ui.column().classes("gap-0.5"):
            ui.label(f"{df_clusters['cluster_id'].nunique() if not df_clusters.empty else 0} Clusters").classes("text-3xl font-black text-zinc-950")
            ui.label("UMAP 기반 비정형 주제 자동 분류").classes("text-xs font-medium text-zinc-600")

# ==============================================================================
# [CHAPTER 01] 공식 사이트 스타일: 노란색 블록 트리맵 + 우측 에디토리얼 요약
# ==============================================================================
with ui.column().props("id=sec-role").classes("w-full max-w-6xl mx-auto px-6 py-12 gap-6"):
    with ui.row().classes("w-full items-end justify-between flex-wrap gap-4"):
        with ui.column().classes("gap-2 max-w-xl"):
            ui.label("CHAPTER 01 · STRUCTURED SURVEY").classes("text-xs font-extrabold tracking-widest text-zinc-500")
            ui.label("Technology").classes("bg-yellow-400 text-zinc-950 text-3xl sm:text-4xl font-black px-3 py-1 w-fit")
            ui.label(
                "직무에 따라 개발자들이 실제로 손에 쥐는 언어는 완전히 다릅니다. "
                "연도와 직무를 선택해 주력 언어의 점유율 블록을 직접 확인해 보세요."
            ).classes("text-sm text-zinc-700 leading-relaxed mt-1")

        # 필터 컨트롤 (무거운 박스 없이 배경 위에 깔끔하게 배치)
        with ui.row().classes("items-center gap-3 flex-wrap"):
            year_select = ui.select(
                years, value=years[0] if years else None, label="설문 연도"
            ).props("outlined dense bg-color=white").classes("w-32")
            role_select = ui.select(
                roles, value=roles[0] if roles else None, label="개발 직무"
            ).props("outlined dense bg-color=white").classes("w-60")
            chart_mode = ui.toggle(
                ["블록 뷰", "막대 뷰"], value="블록 뷰"
            ).props("unelevated dense toggle-color=amber-5 text-color=zinc-800 toggle-text-color=zinc-950")

    role_stage = ui.row().classes("w-full grid grid-cols-1 lg:grid-cols-12 gap-8 items-start mt-2")

    def render_chapter_one():
        role_stage.clear()
        if year_select.value is None or role_select.value is None:
            return
        df_filtered = fetch_role_languages(year_select.value, role_select.value)

        with role_stage:
            if df_filtered.empty:
                ui.label("해당 조건의 데이터가 없습니다.").classes("text-sm text-zinc-500 py-8")
                return

            top_row = df_filtered.iloc[0]
            second_row = df_filtered.iloc[1] if len(df_filtered) > 1 else None
            sample_n = int(top_row["role_total"])

            # 왼쪽 7칸: 배경 위에 바로 얹힌 노란색 블록 트리맵 (공식 사이트 재현)
            with ui.column().classes("lg:col-span-7 w-full"):
                if chart_mode.value == "블록 뷰":
                    fig_tree = px.treemap(
                        df_filtered,
                        path=["language"],
                        values="usage_rate",
                        color="usage_rate",
                        color_continuous_scale=["#fde68a", "#fcd34d", "#facc15", "#eab308"],
                    )
                    fig_tree.update_traces(
                        texttemplate="<b>%{value:.0f}%</b><br><span style='font-size:14px; font-weight:600'>%{label}</span>",
                        textposition="bottom left",
                        textfont=dict(size=22, color="#18181b"),
                        marker=dict(line=dict(width=6, color="#f1f0ec")),
                        hovertemplate="<b>%{label}</b><br>사용 비율: %{value:.2f}%<extra></extra>",
                    )
                    fig_tree.update_layout(
                        height=440,
                        margin=dict(l=0, r=0, t=0, b=0),
                        paper_bgcolor="#f1f0ec",
                        coloraxis_showscale=False,
                    )
                    ui.plotly(fig_tree).classes("w-full")
                else:
                    fig_bar = px.bar(
                        df_filtered,
                        x="language",
                        y="usage_rate",
                        text="usage_rate",
                        labels={"language": "", "usage_rate": "사용 비율 (%)"},
                    )
                    fig_bar.update_traces(
                        marker_color="#facc15",
                        marker_line_width=0,
                        texttemplate="<b>%{text:.1f}%</b>",
                        textposition="outside",
                    )
                    max_val = float(df_filtered["usage_rate"].max())
                    fig_bar.update_yaxes(range=[0, min(108, max_val * 1.18)], gridcolor="#e4e4e7")
                    fig_bar.update_layout(
                        height=440,
                        margin=dict(l=10, r=10, t=10, b=20),
                        paper_bgcolor="#f1f0ec",
                        plot_bgcolor="#f1f0ec",
                    )
                    ui.plotly(fig_bar).classes("w-full")

            # 오른쪽 5칸: 공식 사이트 우측 요약 박스 스타일 (테두리 없이 깔끔한 흰색 매거진 칼럼)
            with ui.column().classes("lg:col-span-5 w-full mt-2 lg:mt-6"):
                with ui.row().classes("gap-0 items-center"):
                    ui.label("Technology").classes("bg-yellow-400 text-zinc-950 font-black text-xs px-2.5 py-1")
                    ui.label("Most popular in selected role").classes("bg-zinc-950 text-white font-bold text-xs px-2.5 py-1")

                with ui.column().classes("bg-white p-6 gap-4 w-full"):
                    ui.label(
                        f"{role_select.value} 직무는 {top_row['language']}가 {top_row['usage_rate']}%로 1위를 기록했습니다"
                    ).classes("text-xl font-extrabold text-zinc-950 leading-snug")

                    second_desc = (
                        f"뒤이어 {second_row['language']}({second_row['usage_rate']}%)가 2위를 차지했습니다. "
                        if second_row is not None else ""
                    )
                    ui.label(
                        f"{year_select.value}년 설문에 참여한 {role_select.value} 응답자 {sample_n:,}명 중 "
                        f"{int(top_row['respondent_count']):,}명이 {top_row['language']}를 사용하고 있습니다. "
                        f"{second_desc}왼쪽 블록의 면적이 클수록 해당 직무에서의 실무 채택률이 높습니다."
                    ).classes("text-sm text-zinc-600 leading-relaxed")

                    # 박스 대신 얇은 가로선으로 구분된 순위 리스트
                    with ui.column().classes("w-full pt-2 gap-0"):
                        for _, r in df_filtered.head(5).iterrows():
                            with ui.row().classes("w-full justify-between items-center py-2 border-t border-zinc-200 text-xs"):
                                ui.label(r["language"]).classes("font-bold text-zinc-900")
                                ui.label(f"{r['usage_rate']}% ({int(r['respondent_count']):,}명)").classes("text-zinc-500")

    year_select.on_value_change(render_chapter_one)
    role_select.on_value_change(render_chapter_one)
    chart_mode.on_value_change(render_chapter_one)
    render_chapter_one()

# ==============================================================================
# [CHAPTER 02] 오픈 캔버스 시계열 섹션: 배경 위에 직접 그려지는 5개년 추이
# ==============================================================================
with ui.column().props("id=sec-trend").classes("w-full max-w-6xl mx-auto px-6 py-16 border-t border-zinc-300 gap-8"):
    with ui.row().classes("w-full grid grid-cols-1 lg:grid-cols-12 gap-8 items-end"):
        with ui.column().classes("lg:col-span-6 gap-2"):
            ui.label("CHAPTER 02 · 5-YEAR TRAJECTORY").classes("text-xs font-extrabold tracking-widest text-zinc-500")
            with ui.row().classes("items-center gap-2.5 flex-wrap"):
                ui.label("5년간의").classes("text-3xl sm:text-4xl font-black text-zinc-950")
                ui.label("언어 패권 변화").classes("bg-yellow-400 text-zinc-950 text-3xl sm:text-4xl font-black px-3 py-0.5")
            ui.label(
                "2022년부터 2026년까지 전체 개발자 응답자의 언어 사용 비율 흐름입니다. "
                "AI 시대의 도래와 함께 Python이 가파르게 상승했고, 시스템 언어에서는 Rust가 꾸준히 성장했습니다."
            ).classes("text-sm text-zinc-700 leading-relaxed mt-1")

        # 우측 6칸: 테두리 없는 3개의 하이라이트 타이포그래피
        with ui.row().classes("lg:col-span-6 grid grid-cols-3 gap-4 border-l-2 border-zinc-900 pl-5"):
            with ui.column().classes("gap-0.5"):
                ui.label(f"{top_rate_max_yr:.1f}%").classes("text-2xl sm:text-3xl font-black text-zinc-950")
                ui.label(f"{max_yr} 전체 1위 ({top_lang_max_yr})").classes("text-xs text-zinc-600")
            with ui.column().classes("gap-0.5"):
                ui.label(py_diff_text).classes("text-2xl sm:text-3xl font-black text-amber-600")
                ui.label("Python 5년 변화폭").classes("text-xs text-zinc-600")
            with ui.column().classes("gap-0.5"):
                ui.label(rust_diff_text).classes("text-2xl sm:text-3xl font-black text-emerald-700")
                ui.label("Rust 5년 변화폭").classes("text-xs text-zinc-600")

    # 네모 카드 없이 배경(#f1f0ec) 위에 바로 그려지는 오픈 캔버스 꺾은선 그래프
    fig_line = px.line(
        df_yearly,
        x="year",
        y="usage_rate",
        color="language",
        markers=True,
        labels={"year": "", "usage_rate": "사용 비율 (%)", "language": ""},
    )
    fig_line.update_xaxes(type="category", showgrid=False, linecolor="#a1a1aa")
    fig_line.update_yaxes(gridcolor="#e4e4e7", zeroline=False)
    fig_line.update_traces(line=dict(width=3), marker=dict(size=8))
    fig_line.update_layout(
        height=430,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="#f1f0ec",
        plot_bgcolor="#f1f0ec",
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0, font=dict(size=12)),
    )
    ui.plotly(fig_line).classes("w-full")

# ==============================================================================
# [CHAPTER 03] 다크 에디토리얼 섹션: 분위기 전환과 함께 보여주는 AI 비정형 분석
# ==============================================================================
with ui.column().props("id=sec-ai").classes("w-full bg-zinc-950 text-zinc-100 py-16 mt-6"):
    with ui.column().classes("w-full max-w-6xl mx-auto px-6 gap-10"):

        # 챕터 03 헤더
        with ui.column().classes("gap-2 max-w-3xl"):
            ui.label("CHAPTER 03 · UNSTRUCTURED AI ANALYSIS").classes("text-xs font-extrabold tracking-widest text-yellow-400")
            with ui.row().classes("items-center gap-3 flex-wrap"):
                ui.label("AI Topic Map").classes("bg-yellow-400 text-zinc-950 text-3xl sm:text-4xl font-black px-3 py-0.5")
                ui.label("한국어 기술 문서 자동 주제 분류").classes("text-3xl sm:text-4xl font-black text-white")
            ui.label(
                "객관식 설문 숫자 너머의 실제 개발 현장 흐름을 읽기 위해, 긴 한국어 문맥을 이해하는 KoBigBird 모델이 "
                "최신 기술 아티클 20편을 읽고 내용이 비슷한 글끼리 가까운 위치에 점으로 배치했습니다."
            ).classes("text-sm text-zinc-400 leading-relaxed mt-1")

        # 좌측 UMAP 산점도(7칸) + 우측 원리 설명(5칸) — 모두 박스 없이 다크 배경 위에 직접 배치
        with ui.row().classes("w-full grid grid-cols-1 lg:grid-cols-12 gap-10 items-center"):
            with ui.column().classes("lg:col-span-7 w-full"):
                fig_scatter = px.scatter(
                    df_clusters,
                    x="umap_x",
                    y="umap_y",
                    color="friendly_group",
                    color_discrete_sequence=["#facc15", "#38bdf8", "#34d399", "#fb7185"],
                    hover_name="title",
                    hover_data={"friendly_group": True, "summary": True, "umap_x": False, "umap_y": False},
                    labels={
                        "umap_x": "문맥 유사도 가로축",
                        "umap_y": "문맥 유사도 세로축",
                        "friendly_group": "AI 분류 그룹",
                        "summary": "요약",
                    },
                )
                fig_scatter.update_traces(marker=dict(size=15, opacity=0.92, line=dict(width=1.5, color="#09090b")))
                fig_scatter.update_xaxes(showgrid=True, gridcolor="#27272a", zeroline=False, showticklabels=False, title="문맥 유사도 공간 (UMAP X)")
                fig_scatter.update_yaxes(showgrid=True, gridcolor="#27272a", zeroline=False, showticklabels=False, title="문맥 유사도 공간 (UMAP Y)")
                fig_scatter.update_layout(
                    height=420,
                    margin=dict(l=10, r=10, t=20, b=10),
                    paper_bgcolor="#09090b",
                    plot_bgcolor="#09090b",
                    font=dict(color="#e4e4e7"),
                    legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0, title=""),
                )
                ui.plotly(fig_scatter).classes("w-full")

            with ui.column().classes("lg:col-span-5 w-full gap-6 border-l border-zinc-800 pl-6"):
                with ui.column().classes("gap-1"):
                    ui.label("01 · 문맥 이해 (KoBigBird)").classes("text-sm font-extrabold text-yellow-400")
                    ui.label("단순 단어 일치가 아니라 글 전체의 문맥을 768차원 의미 벡터로 변환해 주제를 파악합니다.").classes("text-sm text-zinc-300 leading-relaxed")

                with ui.column().classes("gap-1"):
                    ui.label("02 · 거리 기반 배치 (UMAP)").classes("text-sm font-extrabold text-sky-400")
                    ui.label("의미가 비슷한 기사끼리는 가까운 좌표에, 주제가 다른 기사끼리는 멀리 떨어지도록 2차원 지도에 투영했습니다.").classes("text-sm text-zinc-300 leading-relaxed")

                with ui.column().classes("gap-1"):
                    ui.label("03 · 자동 군집화 (K-Means)").classes("text-sm font-extrabold text-emerald-400")
                    ui.label("가까이 모인 점들을 4개의 주제 그룹으로 자동 분류해 어떤 기술 토픽이 형성되었는지 검증합니다.").classes("text-sm text-zinc-300 leading-relaxed")

        # 하단: 박스 그리드 대신 잡지 목차(Index) 스타일로 읽는 수집 기사 리스트
        with ui.column().classes("w-full pt-6 border-t border-zinc-800 gap-4"):
            with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
                ui.label("수집된 실제 한국어 기술 아티클 목록").classes("text-lg font-extrabold text-white")
                group_options = ["전체 보기"] + sorted(df_clusters["friendly_group"].unique().tolist()) if not df_clusters.empty else ["전체 보기"]
                group_filter = ui.select(
                    group_options, value="전체 보기", label="주제 그룹 필터"
                ).props("dark outlined dense").classes("w-72")

            article_list_container = ui.column().classes("w-full gap-0")

            def render_article_index():
                article_list_container.clear()
                filtered_docs = (
                    df_clusters
                    if group_filter.value == "전체 보기"
                    else df_clusters[df_clusters["friendly_group"] == group_filter.value]
                )
                with article_list_container:
                    for _, row in filtered_docs.iterrows():
                        with ui.row().classes("w-full py-4 border-b border-zinc-800/90 items-start justify-between gap-4 flex-wrap"):
                            with ui.column().classes("gap-1 max-w-3xl"):
                                with ui.row().classes("items-center gap-2"):
                                    ui.label(f"#{int(row['doc_id']):02d}").classes("text-xs font-mono text-zinc-500")
                                    ui.label(row["friendly_group"]).classes("text-xs font-bold text-yellow-400")
                                ui.label(row["title"]).classes("text-base font-bold text-white")
                                ui.label(row["summary"]).classes("text-xs text-zinc-400 line-clamp-1")

            group_filter.on_value_change(render_article_index)
            render_article_index()

# 하단 푸터
with ui.column().classes("w-full bg-zinc-950 border-t border-zinc-900 py-8 text-center"):
    ui.label("Built with Python · Pandas · KoBigBird · UMAP · Supabase · NiceGUI | GitHub: twins1909").classes("text-xs text-zinc-500")

ui.run(title="2026 Developer Survey & AI Trend Report", port=8080, reload=False)