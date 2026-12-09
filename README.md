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


DROP TABLE IF EXISTS patients;

-- 라디오 버튼 입력에 맞춘 심플한 환자 테이블 생성

SELECT * FROM patients;

postresql 리눅스 설치방법
sudo apt install postgresql postgresql-contrib

postresql 리눅스 설정방법
sudo -i -u postgres psql


비번설정
ALTER USER postgres WITH PASSWORD '8888'; 
#비밀번호는 알아서 정하세요

파이썬용 데이터베이스 생성
CREATE DATABASE hospital_db OWNER postgres;

새로만든  db 들어가기
\c hospital_db

테이블 만들기
CREATE TABLE patients (
    p_num        INT PRIMARY KEY,          -- NO ('i')
    name         VARCHAR(10) NOT NULL,     -- 이름 ('10s')
    gender       CHAR(1) NOT NULL,         -- 성별 ('c', UI에서 'M'/'F' 전달)
    age          INT,                      -- 나이 ('i')
    blood_type   VARCHAR(6),               -- 혈액형 ('6s')
    height       REAL,                     -- 키 ('f')
    weight       REAL,                     -- 몸무게 ('f')
    disease      VARCHAR(15),              -- 질환 ('15s')
    meds         VARCHAR(15)               -- 복용약 ('15s')
);


<img width="1171" height="661" alt="ui1_1" src="https://github.com/user-attachments/assets/4678b197-53a8-4fb9-a8f9-639f03af9b70" />

<img width="1031" height="761" alt="ui2_1" src="https://github.com/user-attachments/assets/caff4594-1745-445c-844f-b473e9a10d59" />


<img width="1808" height="1066" alt="patient key identify" src="https://github.com/user-attachments/assets/d1a637f8-6927-4729-8521-0134a1abde13" />

<img width="1750" height="887" alt="mornitoring gui" src="https://github.com/user-attachments/assets/0102ee33-5cb1-4cea-905d-8d9bc666ab33" />

<img width="952" height="507" alt="postresql db" src="https://github.com/user-attachments/assets/58f1d6a5-fb7e-404f-a1dd-a62fc08929e1" />
