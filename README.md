# 텔레그램 실시간 검색어 알림 봇

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-green?logo=fastapi) ![Render](https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=white) ![Cloudflare](https://img.shields.io/badge/Cloudflare-F38020?logo=cloudflare&logoColor=white) ![Telegram](https://img.shields.io/badge/Telegram-26A5E4?logo=telegram)

## 1. 프로젝트 개요

실시간 검색어 순위 변동을 10분 간격으로 모니터링하여, 지정된 텔레그램 채널로 알림을 전송하는 자동화 봇입니다. FastAPI 기반의 API 서버를 Render.com에 배포하고, Cloudflare Cron Triggers를 통해 주기적으로 작업을 스케줄링하는 서버리스 아키텍처로 구현되었습니다.

이 프로젝트는 단순히 정보를 제공하는 것을 넘어, 문제 해결 과정(웹 스크래핑 -> API 활용), 클라우드 기반의 자동화된 배포 및 운영 파이프라인 구축 경험을 보여주는 포트폴리오입니다.

## 2. 주요 기능

- **주기적 순위 모니터링:** 10분 간격으로 `signal.bz`의 실시간 검색어 순위를 안정적으로 수집합니다.
- **텔레그램 알림:** 순위 변동 시, MarkdownV2 형식으로 가독성 높게 포맷된 메시지를 텔레그램으로 전송합니다.
- **상세 정보 제공:** 순위, 키워드, 변동 상태(⬆️, ⬇️, 🆕, ➖), 그리고 관련 뉴스 요약 페이지 링크를 포함하여 즉각적인 정보 파악을 돕습니다.
- **RESTful API 제공:** `/rankings` 엔드포인트를 통해 현재 순위 데이터를 JSON 형식으로 제공할 수 있는 확장성을 갖추었습니다.

## 3. 기술 아키텍처

이 프로젝트는 비용 효율적이고 확장 가능한 서버리스 아키텍처를 채택했습니다.

```mermaid
graph TD;
    A["Cloudflare Cron Trigger<br>(10분 간격)"] --> B["Render.com 웹 서비스<br>(FastAPI on Uvicorn)"];
    B --> C["Signal API<br>(api.signal.bz)"];
    B --> D["Telegram Bot API"];
```

- **스케줄링 (Scheduling):** **Cloudflare Cron Triggers**가 10분마다 지정된 HTTP 요청을 발생시켜 전체 프로세스를 시작합니다. 외부 스케줄러를 사용함으로써 애플리케이션 자체는 상태 비저장(stateless)을 유지하고, 스케줄링 로직의 변경이 필요할 때 유연하게 대처할 수 있습니다.
- **애플리케이션 서버 (Application Server):** **Render.com**의 PaaS(Platform as a Service) 환경에 **FastAPI**로 구현된 웹 애플리케이션을 배포합니다. Render는 GitHub 연동을 통해 CI/CD 파이프라인을 자동화하며, 별도의 서버 관리 없이 애플리케이션을 운영할 수 있게 해줍니다.
- **핵심 로직 (Core Logic):** FastAPI 애플리케이션은 `/run` 엔드포인트를 통해 외부 호출을 수신합니다. 호출 시 `httpx` 라이브러리를 사용하여 `api.signal.bz`로부터 최신 검색어 순위 데이터를 비동기적으로 가져옵니다.
- **알림 (Notification):** `python-telegram-bot` 라이브러리를 사용하여 처리된 데이터를 지정된 텔레그램 채널에 메시지로 전송합니다. 모든 민감 정보(API 토큰, 채팅 ID)는 Render의 환경 변수를 통해 안전하게 관리됩니다.

## 4. 문제 해결 및 기술 의사결정 과정

이 프로젝트는 초기 목표를 달성하기 위해 여러 기술적 접근을 시도하며 발전했습니다. 이 과정은 문제 분석 및 해결 능력을 보여줍니다.

- **1차 시도 (정적 스크래핑):** `httpx`와 `BeautifulSoup`을 이용한 초기 접근은 대상 웹사이트가 JavaScript로 동적 렌더링(SPA)되어 실패했습니다.
- **2차 시도 (동적 스크래핑):** `Playwright`를 도입하여 브라우저 자동화를 시도했으나, 간헐적인 타임아웃과 복잡한 DOM 구조로 인해 링크 추출에 어려움을 겪었습니다. 이는 불안정한 솔루션이라 판단했습니다.
- **최종 해결 (API 활용):** 개발자 도구를 통해 숨겨진 `api.signal.bz/news/realtime` 엔드포인트를 발견, 이를 활용하기로 결정했습니다. 이 전환을 통해 다음과 같은 이점을 얻었습니다.
  - **안정성 및 효율성:** 브라우저 렌더링 과정이 불필요해져 리소스 사용량이 감소하고 실행 속도가 크게 향상되었습니다.
  - **데이터 정합성:** 정제된 JSON 데이터를 직접 수신하여 파싱 오류의 가능성을 원천적으로 차단했습니다.
  - **유지보수 용이성:** 웹사이트의 UI 변경에 영향을 받지 않는 견고한 구조를 완성했습니다.

## 5. 로컬 개발 환경 설정

### 5.1. 사전 준비

1. **Python 3.10+** 설치
2. **저장소 클론:**

   ```bash
   git clone https://github.com/Jay-Bang/TelegramSearchAlert.git
   cd TelegramSearchAlert
   ```

3. **가상 환경 생성 및 활성화:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **의존성 설치:**

   ```bash
   pip install -r requirements.txt
   ```

### 5.2. 환경 변수 설정

프로젝트 루트에 `.env` 파일을 생성하고 아래 내용을 채웁니다. 이 파일은 `.gitignore`에 의해 버전 관리에서 제외됩니다.

```
# .env
BOT_TOKEN="YOUR_BOT_TOKEN_HERE"
CHAT_ID="YOUR_CHAT_ID_HERE"
```

- `BOT_TOKEN`: 텔레그램 `@BotFather`를 통해 발급받은 API 토큰
- `CHAT_ID`: 알림을 수신할 채널/사용자의 ID. `get_chat_id.py` 스크립트를 실행하여 얻을 수 있습니다.

### 5.3. Chat ID 확인

필요 시, 다음 명령어로 `get_chat_id.py`를 실행하고 봇에게 메시지를 보내 Chat ID를 확인합니다.

```bash
# .env 파일이 필요하지 않습니다. config.py를 임시로 사용합니다.
# get_chat_id.py가 config.py를 참조하므로, 임시 파일을 생성합니다.
echo "BOT_TOKEN='YOUR_BOT_TOKEN_HERE'" > config.py
python3 get_chat_id.py
rm config.py # 확인 후 임시 파일 삭제
```

### 5.4. 로컬 서버 실행

`uvicorn`을 사용하여 FastAPI 애플리케이션을 로컬에서 실행합니다.

```bash
uvicorn app:app --reload --env-file .env
```

서버가 실행되면 `http://127.0.0.1:8000/docs`에서 API 문서를 확인할 수 있으며, `http://127.0.0.1:8000/run`으로 직접 요청을 보내 알림 기능을 테스트할 수 있습니다.

## 6. 배포 가이드

### 6.1. Render.com에 배포

1. Render.com에 가입하고 대시보드에서 **'New + > Web Service'**를 선택합니다.
2. **GitHub 계정을 연동**하고 이 프로젝트의 레포지토리를 선택합니다.
3. 다음과 같이 서비스 설정을 구성합니다.
   - **Name:** 서비스 이름 (예: `telegram-alert-bot`)
   - **Region:** 원하는 서버 지역 선택
   - **Branch:** 배포할 브랜치 (예: `main`)
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. **'Advanced'** 섹션에서 **'Add Environment Variable'**을 클릭하여 `BOT_TOKEN`과 `CHAT_ID`를 추가합니다.
5. **'Create Web Service'**를 클릭하여 배포를 시작합니다. 배포가 완료되면 서비스 URL(예: `https://telegram-alert-bot.onrender.com`)이 생성됩니다.

### 6.2. Cloudflare Cron Trigger 설정

1. Cloudflare 계정에 로그인 후 **Workers & Pages** > **Overview**로 이동합니다.
2. **'Create application'** > **'Create Worker'**를 선택하고 기본 Worker를 생성합니다.
3. 생성된 Worker의 설정에서 **Triggers** > **Cron Triggers** > **'Add Cron Trigger'**를 선택합니다.
4. 다음과 같이 설정합니다.
   - **Cron:** `*/10 * * * *` (10분마다 실행)
   - **URL:** Render에서 생성된 서비스 URL에 `/run`을 추가 (예: `https://telegram-alert-bot.onrender.com/run`)
   - **Method:** `GET`

이제 10분마다 Cloudflare가 Render에 배포된 애플리케이션의 `/run` 엔드포인트를 호출하여, 텔레그램 알림이 자동으로 전송됩니다.

## 7. 프로젝트 구조

```
.
├── .gitignore      # Git 버전 관리 제외 목록
├── app.py          # FastAPI 애플리케이션 (핵심 로직)
├── get_chat_id.py  # 텔레그램 Chat ID 확인용 유틸리티
├── PLAN.md         # 프로젝트 기획 및 히스토리 문서
├── README.md       # 프로젝트 설명서 (현재 파일)
└── requirements.txt# Python 의존성 목록
```

## 8. 향후 개선 방향

- **상태 저장 및 비교 로직 강화:** 현재는 호출될 때마다 무조건 메시지를 보내지만, 외부 DB(예: Redis, Vercel KV)와 연동하여 이전 순위와 비교, 실제로 변동이 있을 때만 알림을 보내는 고도화된 로직 구현
- **사용자 인터랙션 추가:** 텔레그램 봇 명령어를 통해 특정 키워드 알림을 구독/해지하거나, 알림 주기를 동적으로 변경하는 기능 추가
- **모니터링 및 로깅:** FastAPI 미들웨어를 사용하여 API 요청/응답 로깅 및 오류 발생 시 알림을 받는 모니터링 시스템 구축

## 9. 실행 결과 (Screenshots)

<p align="center">
  <img src="assets/TelegramSearchAlert_scr_1.png" alt="봇 알림" width="200"/>
  <img src="assets/TelegramSearchAlert_scr_2.png" alt="봇 채팅 내역" width="200"/>
  <img src="assets/TelegramSearchAlert_scr_3.png" alt="링크 클릭" width="200"/>
  <img src="assets/TelegramSearchAlert_scr_4.png" alt="뉴스 요약 페이지" width="200"/>
</p>