#include <SPI.h>
#include <MFRC522.h>

#define RST_PIN         9
#define SS_PIN          10

MFRC522 mfrc522(SS_PIN, RST_PIN);   // MFRC522 인스턴스 생성
MFRC522::MIFARE_Key key;

// 파이썬과 정확하게 일치하는 63바이트 구조체 정의
struct __attribute__((__packed__)) PatientData {
    int32_t p_num;       // 환자 고유 번호 (4바이트 정수)
    char name[10];       // 이름 (10바이트)
    char gender;         // 성별 (1바이트)
    int32_t age;         // 나이 (4바이트 정수)
    char blood[6];       // 혈액형 (6바이트)
    float height;        // 키 (4바이트)
    float weight;        // 몸무게 (4바이트)
    char disease[15];    // 질병 (15바이트)
    char medication[15]; // 복용약 (15바이트)
};

PatientData patient;
const int PACKET_SIZE = sizeof(PatientData); // 정확히 63바이트 계산됨
byte serialBuffer[sizeof(PatientData)];
bool dataReady = false;

const byte startBlock = 4; // 데이터 기록/읽기 시작 블록 번호

void setup() {
    Serial.begin(9600); // PyQt6 연결용 시리얼
    SPI.begin();        // SPI 버스 초기화
    mfrc522.PCD_Init(); // MFRC522 카드 초기화

    // MIFARE 기본 공장 비밀번호 0xFF 설정
    for (byte i = 0; i < 6; i++) {
        key.keyByte[i] = 0xFF;
    }
}

void loop() {
    // 시리얼 명령 수신
    if (Serial.available() > 0) {
        byte cmd = Serial.read();

        // [1] 등록(Enroll) 처리: 헤더가 0x02일 때
        if (cmd == 0x02) {
            long timeout = millis();
            while (Serial.available() < PACKET_SIZE) {
                if (millis() - timeout > 1000) return; // 1초 타임아웃
            }
            Serial.readBytes(serialBuffer, PACKET_SIZE);
            memcpy(&patient, serialBuffer, PACKET_SIZE);
            dataReady = true;
            Serial.println("PC -> Arduino: Data Received. Present RFID Tag...");
        }
        
        // [2] 조회(Read) 처리: 헤더가 0x03일 때 (새로 통합된 영역)
        else if (cmd == 0x03) {
            bool cardDetected = false;
            
            // 카드가 접촉될 때까지 최대 5초간 집중 대기
            for (int i = 0; i < 500; i++) { 
                if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
                    cardDetected = true;
                    break;
                }
                delay(10);
            }

            if (!cardDetected) {
                Serial.write(0x05); // 카드 미감지 오류 코드 송신
                return;
            }

            // RFID 카드 각 블록으로부터 63바이트 분할 로드
            byte *dataPtr = (byte *)&patient;
            int bytesRead = 0;
            byte currentBlock = startBlock;  
            MFRC522::StatusCode status;
            byte blockBuffer[18]; // MIFARE_Read 버퍼는 내부 규격상 최소 18바이트 필요합니다.

            while (bytesRead < PACKET_SIZE) {
                // 섹터 트레일러(보안 키 블록) 우회
                if ((currentBlock + 1) % 4 == 0) {
                    currentBlock++;
                }

                // 블록 인증
                status = mfrc522.PCD_Authenticate(MFRC522::PICC_CMD_MF_AUTH_KEY_A, currentBlock, &key, &(mfrc522.uid));
                if (status != MFRC522::STATUS_OK) {
                    Serial.write(0x06); // 인증 실패 코드 송신
                    mfrc522.PICC_HaltA(); mfrc522.PCD_StopCrypto1();
                    return;
                }

                // 16바이트 단위 읽기
                byte size = sizeof(blockBuffer);
                status = mfrc522.MIFARE_Read(currentBlock, blockBuffer, &size);
                if (status != MFRC522::STATUS_OK) {
                    Serial.write(0x07); // 데이터 읽기 실패 코드 송신
                    mfrc522.PICC_HaltA(); mfrc522.PCD_StopCrypto1();
                    return;
                }

                int chunk = min(16, PACKET_SIZE - bytesRead);
                memcpy(dataPtr + bytesRead, blockBuffer, chunk);

                bytesRead += chunk;
                currentBlock++;
            }

            mfrc522.PICC_HaltA();
            mfrc522.PCD_StopCrypto1();

            // 성공 코드(0x04)와 구조체 데이터 수신 버퍼로 전송
            Serial.write(0x04);
            Serial.write((byte *)&patient, PACKET_SIZE);
        }
    }

    // 등록 데이터 대기 상태에서 카드 접촉 시 쓰기 수행
    if (dataReady) {
        if ( ! mfrc522.PICC_IsNewCardPresent()) return;
        if ( ! mfrc522.PICC_ReadCardSerial()) return;

        Serial.println("Tag detected. Writing data...");

        byte *dataPtr = (byte *)&patient;
        int bytesWritten = 0;
        byte currentBlock = startBlock;
        MFRC522::StatusCode status;

        while (bytesWritten < PACKET_SIZE) {
            if ((currentBlock + 1) % 4 == 0) {
                currentBlock++;
            }

            status = mfrc522.PCD_Authenticate(MFRC522::PICC_CMD_MF_AUTH_KEY_A, currentBlock, &key, &(mfrc522.uid));
            if (status != MFRC522::STATUS_OK) {
                Serial.print("Auth failed for block "); Serial.println(currentBlock);
                mfrc522.PICC_HaltA(); mfrc522.PCD_StopCrypto1();
                return;
            }

            byte blockBuffer[16] = {0};
            int chunk = min(16, PACKET_SIZE - bytesWritten);
            memcpy(blockBuffer, dataPtr + bytesWritten, chunk);

            status = mfrc522.MIFARE_Write(currentBlock, blockBuffer, 16);
            if (status != MFRC522::STATUS_OK) {
                Serial.print("Write failed at block "); Serial.println(currentBlock);
                mfrc522.PICC_HaltA(); mfrc522.PCD_StopCrypto1();
                return;
            }

            bytesWritten += chunk;
            currentBlock++;
        }

        Serial.println("Successfully written all patient data to RFID Tag!");
        dataReady = false; 
        mfrc522.PICC_HaltA();
        mfrc522.PCD_StopCrypto1();
    }
}
