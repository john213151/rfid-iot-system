# rfid-iot-system


## 📁 프로젝트 구조

```text
.
├── device/
│   ├── project1_1_1.ino
│   └── project1.ino
├── user/
│   ├── __pycache__/
│   │   └── MyThread.cpython-312.pyc
│   ├── ui origin/
│   │   ├── patient_interface1.ui
│   │   └── patient_monitoring.ui
│   ├── ui origin2/
│   │   ├── patient_interface1.ui
│   │   └── patient_monitoring.ui
│   ├── ui renew/
│   │   ├── patient_interface1.ui
│   │   └── patient_monitoring.ui
│   ├── ui renew english/
│   │   ├── patient_interface1.ui
│   │   └── patient_monitoring.ui
│   ├── dropman_detection.py
│   ├── hospital_db_backup.sql
│   ├── MyThread.py
│   ├── patient_interface1.ui
│   ├── patient_interface2.py
│   ├── patient_monitoring.py
│   └── patient_monitoring.ui
└── README.md
```

* **8 directories, 19 files**


## 🐘 PostgreSQL 설치 및 DB 설정 가이드

### 1. PostgreSQL 설치 (Linux / Ubuntu)
터미널에서 아래 명령어를 실행하여 PostgreSQL을 설치합니다.

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

### 2. PostgreSQL 접속 및 초기 설정
`postgres` 관리자 계정으로 접속한 뒤 비밀번호를 설정하고, 프로젝트용 데이터베이스를 생성합니다.

```bash
# PostgreSQL 접속
sudo -i -u postgres psql
```

```sql
-- 관리자 비밀번호 설정 (원하는 비밀번호로 변경 가능)
ALTER USER postgres WITH PASSWORD '8888';

-- 파이썬 연동용 데이터베이스 생성
CREATE DATABASE hospital_db OWNER postgres;

-- 생성한 데이터베이스로 이동
\(\c\) hospital_db
```

### 3. 환자 테이블(`patients`) 생성
기존 테이블이 있을 경우 삭제 후, 라디오 버튼 및 UI 입력 규격에 맞춘 환자 테이블을 생성합니다.

```sql
-- 기존 테이블 초기화
DROP TABLE IF EXISTS patients;

-- 라디오 버튼 입력에 맞춘 심플한 환자 테이블 생성
CREATE TABLE patients (
    p_num INT PRIMARY KEY,          -- NO ('i')
    name VARCHAR(10) NOT NULL,      -- 이름 ('10s')
    gender CHAR(1) NOT NULL,        -- 성별 ('c', UI에서 'M'/'F' 전달)
    age INT,                        -- 나이 ('i')
    blood_type VARCHAR(6),          -- 혈액형 ('6s')
    height REAL,                    -- 키 ('f')
    weight REAL,                    -- 몸무게 ('f')
    disease VARCHAR(15),            -- 질환 ('15s')
    meds VARCHAR(15)                -- 복용약 ('15s')
);

-- 테이블 생성 및 데이터 확인
SELECT * FROM patients;
```


<img width="1171" height="661" alt="ui1_1" src="https://github.com/user-attachments/assets/4678b197-53a8-4fb9-a8f9-639f03af9b70" />

<img width="1031" height="761" alt="ui2_1" src="https://github.com/user-attachments/assets/caff4594-1745-445c-844f-b473e9a10d59" />


<img width="1808" height="1066" alt="patient key identify" src="https://github.com/user-attachments/assets/d1a637f8-6927-4729-8521-0134a1abde13" />

<img width="1750" height="887" alt="mornitoring gui" src="https://github.com/user-attachments/assets/0102ee33-5cb1-4cea-905d-8d9bc666ab33" />

<img width="952" height="507" alt="postresql db" src="https://github.com/user-attachments/assets/58f1d6a5-fb7e-404f-a1dd-a62fc08929e1" />


## License & Copyright
Copyright © 2026 김진욱 (Jinuk Kim). All rights reserved.  

All source code, hardware designs, and demonstration media in this repository are the intellectual property of the author. 
Unauthorized reproduction or commercial use is strictly prohibited.


Contact: fryders.warth [at] gmail [dot] com
