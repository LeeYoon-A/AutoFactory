# 🚗 AutoFactory IT Management System

자동차 부품 제조기업의 **IT 자산 및 장애 관리 시스템**입니다.

Flask와 MySQL을 활용하여 IT 자산을 관리하고,  
장애 접수부터 처리 완료까지의 업무 흐름을 기록할 수 있도록 구현했습니다.

---

## 📌 프로젝트 소개

기업에서 사용하는 PC, 노트북, 모니터, 프린터 등의 IT 자산을 등록하고 관리할 수 있습니다.

장애가 발생하면 **접수 → 진행 중 → 완료** 과정을 기록하며, 자산별 장애 및 수리 이력을 조회할 수 있습니다.

Dashboard에서는 전체 자산과 장애 처리 현황을 한눈에 확인할 수 있습니다.

---

## 🛠 기술 스택

| 구분 | 기술 |
| --- | --- |
| Language | Python |
| Backend | Flask |
| Database | MySQL |
| Frontend | HTML, CSS |
| Visualization | Chart.js |
| Version Control | Git, GitHub |

---

## ✨ 주요 기능

### 📊 Dashboard

- 전체 자산 및 장애 현황 조회
- 자산 종류별 통계 시각화
- 자산 상태별 통계 시각화
- 장애 처리 상태별 통계 시각화
- 최근 장애 이력 조회

### 💻 IT 자산 관리

- 자산 등록, 조회, 수정, 삭제
- 자산번호 및 자산명 검색
- 자산 상태별 필터
- 장애 이력이 있는 자산의 삭제 제한

### 🔧 장애 관리

- 자산별 장애 접수
- 장애 내용 및 처리 상태 수정
- 장애 완료 처리
- 장애 접수 및 완료 시 자산 상태 자동 변경
- 장애 및 수리 이력 관리

### 📄 자산 상세 조회

- 자산 기본 정보 조회
- 부서 및 사용자 정보 조회
- 자산별 장애 및 수리 이력 조회

---

## 📷 프로젝트 화면

### 1. Dashboard

![Dashboard](images/dashboard.png)

Dashboard에서는 전체 IT 자산과 장애 처리 현황을 한눈에 확인할 수 있습니다.

Chart.js를 활용하여 자산 종류별 현황, 자산 상태별 비율, 장애 처리 현황을 시각화했으며 최근 장애 이력도 함께 제공합니다.

---

### 2. IT 자산 목록

![IT 자산 목록](images/asset-list.png)

등록된 IT 자산을 조회하고 관리할 수 있습니다.

검색 기능과 상태별 필터를 제공하며 자산 정보 수정 및 삭제 기능을 지원합니다.

---

### 3. 장애 관리

![장애 관리](images/repair-list.png)

자산별 장애를 접수하고 처리 상태를 관리할 수 있습니다.

접수, 진행 중, 완료 상태를 구분하여 관리하며 장애 완료 시 자산 상태가 자동으로 변경됩니다.

---

### 4. 자산 상세 조회

![자산 상세 조회](images/asset-detail.png)

선택한 자산의 상세 정보와 해당 자산에서 발생한 장애 및 수리 이력을 함께 조회할 수 있습니다.

---

## 📂 프로젝트 구조

```text
AutoFactory
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── images
│   ├── dashboard.png
│   ├── asset-list.png
│   ├── repair-list.png
│   └── asset-detail.png
│
├── static
│   └── style.css
│
└── templates
    ├── index.html
    ├── asset_form.html
    ├── asset_detail.html
    ├── repair_list.html
    ├── repair_form.html
    └── repair_edit.html
```


---

## 🗃 데이터베이스 관계도 (ERD)

프로젝트에서 사용한 주요 테이블과 관계를 나타낸 ERD입니다.

![ERD](images/erd.png)

---




## 🗄 데이터베이스

MySQL을 사용하여 IT 자산과 장애 이력을 관리했습니다.

### 주요 테이블

- **departments** : 부서 정보 관리
- **assets** : IT 자산 정보 관리
- **repair_history** : 장애 및 수리 이력 관리

### 테이블 관계

- 하나의 부서는 여러 개의 IT 자산을 가질 수 있습니다.
- 하나의 IT 자산은 여러 개의 장애 이력을 가질 수 있습니다.
- 장애 이력이 있는 자산은 삭제되지 않도록 데이터 무결성을 고려했습니다.

---

## 🚀 실행 방법

### 1. 저장소 복제

```bash
git clone https://github.com/본인GitHub아이디/AutoFactory.git
```

### 2. 프로젝트 폴더 이동

```bash
cd AutoFactory
```

### 3. 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 4. MySQL 데이터베이스 생성

```sql
CREATE DATABASE autofactory;
```

### 5. `.env` 파일 생성

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=autofactory
```

### 6. 실행

```bash
python app.py
```

브라우저에서 아래 주소로 접속합니다.

```text
http://127.0.0.1:5000
```

---

## 🎯 프로젝트를 통해 배운 점

- Flask 기반 웹 애플리케이션 개발 과정을 경험했습니다.
- MySQL과 Flask를 연동하여 CRUD 기능을 구현했습니다.
- SQL JOIN을 활용한 데이터 조회를 구현했습니다.
- Chart.js를 활용하여 통계 데이터를 시각화했습니다.
- 외래키를 활용하여 데이터 무결성을 고려한 데이터베이스를 설계했습니다.
- Git과 GitHub를 활용하여 기능 단위로 버전을 관리했습니다.

---

## 👨‍💻 Developer

**이윤아**

Computer Engineering, Kyonggi University

GitHub : https://github.com/LeeYoon-A