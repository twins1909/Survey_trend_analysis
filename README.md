# 📊 개발자 프로그래밍 언어 트렌드 & 한국어 기술 문서 AI 분석 리포트

> **Stack Overflow 글로벌 개발자 설문(2022–2026) 정형 통계 분석**과 **KoBigBird · UMAP · K-Means 기반 한국어 기술 문서 비정형 AI 분석**을 결합하고, **Supabase(PostgreSQL)** 및 **NiceGUI**를 활용해 매거진 스타일의 인터랙티브 웹 리포트로 구현한 프로젝트입니다.

---

## 1. 프로젝트 개요 및 기획 배경
* **개발 인원:** 1인 개인 프로젝트 (소프트웨어전공 이건우)
* **기획 의도:** 단순한 언어 인기 순위를 넘어 **최근 5개년(2022–2026)의 연도별 패권 변화**와 **직무별(프론트엔드, 백엔드, 데이터/AI 등) 주력 언어 채택률**을 정량적으로 비교하기 위해 기획했습니다.
* **중간발표 피드백 반영 및 고도화:** 객관식 설문 숫자(정형 데이터)만으로는 파악하기 어려운 실제 개발 현장의 기술 이슈를 읽기 위해, **한국어 개발자 기술 아티클(비정형 텍스트)**을 추가로 수집하고 **KoBigBird 임베딩 + UMAP 차원 축소 + K-Means 군집화** 파이프라인을 구축했습니다.

---

## 2. 시스템 아키텍처 및 데이터 파이프라인

1. **정형 데이터 파이프라인 (`notebooks/01_survey_trend_analysis.ipynb`)**
   * Stack Overflow Developer Survey (2022–2026) 원본 데이터 로드 및 직무·언어 결측치 제거
   * 복수 응답(`;`) 분리(`explode`) 및 7개 핵심 직무 표준화 매핑 후 주요 8개 언어(Python, JavaScript, Java, C++, C#, C, Go, Rust) 사용 비율(%) 산출
2. **비정형 AI 파이프라인 (`notebooks/02_kobigbird_umap_clustering.ipynb`)**
   * 국내 개발자 기술 커뮤니티(GeekNews RSS)에서 한국어 기술 아티클 수집 및 HTML 정제
   * **`monologg/kobigbird-bert-base`** 모델로 문서당 **768차원 의미 벡터** 추출 (Mean Pooling)
   * **UMAP**으로 2차원 문맥 유사도 좌표(`umap_x`, `umap_y`) 축소 후 **K-Means 군집화** 및 **TF-IDF 기반 주제 키워드** 추출
3. **데이터베이스 및 웹 대시보드 (`src/db_manager.py`, `app.py`)**
   * 전처리된 결과물을 **Supabase(PostgreSQL)**의 3개 정규화 테이블(`yearly_language`, `role_language`, `text_clusters`)에 적재
   * `psycopg`를 통한 SQL 실시간 조건 조회 및 **NiceGUI + Plotly** 기반 스크롤형 에디토리얼 웹 리포트 구현

---

## 3. 사용 기술 스택 (Tech Stack)
* **Language:** Python 3.13
* **Data Analysis & AI/NLP:** Pandas, NumPy, PyTorch, Hugging Face Transformers (`KoBigBird`), UMAP-learn, Scikit-learn
* **Database:** Supabase (PostgreSQL), `psycopg`
* **Web & Visualization:** NiceGUI, Plotly
* **Environment & Tools:** Google Colab (T4 GPU), VS Code, Git / GitHub

---

## 4. 웹 리포트 주요 화면 및 분석 인사이트

### Chapter 01 · Technology by Role (연도·직무별 주력 언어 점유율)
![Chapter 01 직무별 언어 점유율](assets/chapter1_role.png)
* **인터랙티브 직무 분석:** 설문 연도(2022–2026)와 7개 개발 직무를 선택하면 Supabase PostgreSQL에서 실시간 집계하여 **비율 블록(Treemap)**과 **막대그래프**로 시각화합니다.
* **핵심 결과:** 2026년 기준 `Data Scientist / AI` 직무에서는 **Python(89.28%)**이 압도적 1위를 기록했으며, 직무별 주력 기술 스택의 분화를 수치로 입증했습니다.

### Chapter 02 · 5-Year Trajectory (2022–2026 연도별 언어 변화 추이)
![Chapter 02 5개년 언어 변화 추이](assets/chapter2_trend.png)
* **시계열 트렌드 분석:** 최근 5년간 전체 유효 응답자의 언어 사용 비율 변화를 비교했습니다.
* **핵심 결과:** AI 생태계 확장에 따라 **Python 사용률이 2022년 약 45%대에서 2026년 약 59% 수준으로 가파르게 상승**하며 JavaScript를 바짝 추격했고, 시스템 프로그래밍 영역에서는 **Rust**가 매년 꾸준한 성장세를 보였습니다.

### Chapter 03 · AI Topic Map (한국어 기술 문서 자동 주제 분류)
![Chapter 03 비정형 AI 군집 분석](assets/chapter3_ai_map.png)
* **비정형 문맥 군집화:** 긴 한국어 문맥을 처리하는 **KoBigBird**와 **UMAP**을 통해 수집된 기술 아티클을 2차원 유사도 지도에 투영하고 **4개 주제 그룹**으로 자동 분류했습니다.
* **기사 리더기 연동:** 하단 주제 그룹 필터를 통해 AI가 같은 클러스터로 묶은 실제 한국어 기사의 제목과 요약을 즉시 검증할 수 있습니다.

---

## 5. 프로젝트 디렉토리 구조
```text
Survey_trend_analysis/
├── assets/                  # 웹 리포트 실행 화면 스크린샷
├── data/                    # 전처리 완료된 정제 CSV 3종
│   ├── processed_yearly_language.csv
│   ├── processed_role_language.csv
│   └── processed_text_clusters.csv
├── notebooks/               # Google Colab 데이터 분석 및 AI 모델링 노트북
│   ├── 01_survey_trend_analysis.ipynb
│   └── 02_kobigbird_umap_clustering.ipynb
├── src/
│   └── db_manager.py        # Supabase(PostgreSQL) 테이블 생성, 데이터 적재 및 SQL 조회
├── app.py                   # NiceGUI + Plotly 기반 에디토리얼 웹 리포트 실행 파일
├── requirements.txt         # 프로젝트 의존성 패키지 목록
├── .env.example             # 환경변수 설정 예시 파일 (민감 정보 제외)
├── .gitignore               # .env 및 캐시 파일 업로드 차단 설정
└── README.md                # 프로젝트 포트폴리오 문서
```

---

## 6. 본인 기여도 및 트러블슈팅 경험 (1인 개발 100%)
* **기획 · 데이터 전처리 · AI 모델링 · DB 구축 · 웹 UI 디자인 전 과정 단독 수행**
* **[트러블슈팅 1] 2026년 설문 데이터 스키마 변경 대응:** 2022–2025년 파일과 달리 2026년 아카이브의 컬럼명 체계가 개편되어 발생한 `KeyError`를 해결하기 위해, CSV 헤더를 동적으로 탐색해 직무·언어 컬럼을 자동 매핑하는 전처리 로직을 구현했습니다.
* **[트러블슈팅 2] DB 접속 URI 특수문자 파싱 오류 해결:** Supabase 연결 시 비밀번호 내 특수문자(`@`)로 인해 발생한 `psycopg` 파싱 오류를 URL 인코딩(`%40`) 처리 및 `.env` 환경변수 분리로 해결하여 보안과 연결 안정성을 확보했습니다.
* **[UI/UX 개선] 유저 친화적 에디토리얼 리포트 개편:** 단순 관리자형 카드 레이아웃에서 벗어나 Stack Overflow 공식 리포트 스타일의 스크롤형 챕터 구조, 비율 블록 트리맵, 핵심 수치 자동 요약 카드를 적용해 발표 전달력을 높였습니다.

---

## 7. 희망 취업 직무(데이터 분석 · AI 엔지니어) 연계성
* **End-to-End 데이터 파이프라인 구축:** 원천 데이터 수집부터 Pandas 전처리, PostgreSQL 적재, SQL 기반 실시간 대시보드 서빙까지 **데이터 분석 실무의 전체 사이클**을 구현했습니다.
* **정형·비정형 통합 분석 역량:** 수치 통계 분석에 그치지 않고 사전학습 언어모델(**KoBigBird**) 임베딩과 차원 축소(**UMAP**)를 실제 데이터에 적용함으로써 **AI/NLP 기반 비정형 텍스트 분석 역량**을 입증했습니다.

---

## 8. 로컬 실행 방법 (How to Run)
```bash
# 1. 저장소 클론
git clone [https://github.com/twins1909/Survey_trend_analysis.git](https://github.com/twins1909/Survey_trend_analysis.git)
cd Survey_trend_analysis

# 2. 필수 패키지 설치
pip install -r requirements.txt

# 3. 환경변수 설정 (.env.example을 복사해 .env 생성 후 Supabase DB URL 입력)
cp .env.example .env

# 4. Supabase 테이블 생성 및 데이터 적재
python src/db_manager.py

# 5. NiceGUI 웹 리포트 실행 (http://localhost:8080)
python app.py
```