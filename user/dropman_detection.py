import cv2
import mediapipe as mp
import numpy as np
import math

# MediaPipe 솔루션 초기화
mp_pose = mp.solutions.pose
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

# 모델 로드 (일반 노트북 CPU 최적화를 위해 가벼운 설정 적용)
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,       # 0: 빠름, 1: 균형, 2: 정확함 (노트북 사양에 따라 조절)
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,     # 눈 주변 및 입술 랜드마크 정밀 추출
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# 카메라 연결 (0은 노트북 내장 웹캠, 외장 웹캠은 1 또는 2)
cap = cv2.VideoCapture(0)

# 실시간 모니터링 변수
fall_counter = 0

def analyze_ceiling_pose(landmarks):
    """
    천장 뷰 기준 누움 상태 판별 함수
    서 있을 때는 머리-어깨만 보이지만, 누우면 머리-골반-발끝이 화면에 넓게 펼쳐집니다.
    """
    # 핵심 관절 추출 (코, 왼쪽 어깨, 오른쪽 어깨, 왼쪽 골반, 오른쪽 골반)
    nose = landmarks[mp_pose.PoseLandmark.NOSE]
    l_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
    r_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
    l_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
    r_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
    
    # 1. 상체 길이 계산 (어깨 중심과 골반 중심 사이의 2D 거리)
    # 천장 뷰에서는 누웠을 때 이 거리가 서 있을 때보다 훨씬 길어집니다.
    shoulder_center_x = (l_shoulder.x + r_shoulder.x) / 2
    shoulder_center_y = (l_shoulder.y + r_shoulder.y) / 2
    hip_center_x = (l_hip.x + r_hip.x) / 2
    hip_center_y = (l_hip.y + r_hip.y) / 2
    
    upper_body_length = math.sqrt((shoulder_center_x - hip_center_x)**2 + (shoulder_center_y - hip_center_y)**2)
    
    # 임계값 설정 (카메라 높이에 따라 튜닝 필요, 프로토타입 기준 0.25)
    if upper_body_length > 0.23:
        return True, upper_body_length
    return False, upper_body_length

def analyze_pain_expression(face_landmarks):
    """
    안면 랜드마크 변위를 통한 통증/당황 표정 분석 (간이 인덱스)
    미간 찌푸림(눈썹 사이 좁아짐)과 입 벌림(입술 상하 거리)을 측정합니다.
    """
    landmarks = face_landmarks.landmark
    
    # MediaPipe Face Mesh 주요 인덱스
    # 55: 왼쪽 눈썹 안쪽, 285: 오른쪽 눈썹 안쪽
    # 13: 윗입술 중앙 내부, 14: 아랫입술 중앙 내부
    
    p55 = np.array([landmarks[55].x, landmarks[55].y])
    p285 = np.array([landmarks[285].x, landmarks[285].y])
    p13 = np.array([landmarks[13].x, landmarks[13].y])
    p14 = np.array([landmarks[14].x, landmarks[14].y])
    
    # 미간 거리 및 입 벌림 거리 계산
    eyebrow_dist = np.linalg.norm(p55 - p285)
    mouth_dist = np.linalg.norm(p13 - p14)
    
    # 기본 상태 대비 변화율로 판단해야 하나, 프로토타입용 절대 기준값 적용
    # 입을 크게 벌리거나(비명/당황) 미간을 극도로 찌푸릴 때 수치 상승
    pain_score = 0.0
    if mouth_dist > 0.05:  # 입이 벌어짐
        pain_score += 0.5
    if eyebrow_dist < 0.03: # 미간을 찌푸림
        pain_score += 0.5
        
    return pain_score, eyebrow_dist, mouth_dist

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("카메라 신호를 받을 수 없습니다.")
        break
        
    # 미러링 해제 및 RGB 변환
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # 1단계: 신체 포즈 추적
    pose_results = pose.process(rgb_frame)
    status_text = "Status: Normal"
    pain_text = "Pain: N/A"
    
    if pose_results.pose_landmarks:
        # 천장 뷰 기준 누움 상태 검증
        is_lying, body_len = analyze_ceiling_pose(pose_results.pose_landmarks.landmark)
        
        # 화면에 포즈 스켈레톤 그리기
        mp_drawing.draw_landmarks(frame, pose_results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        
        if is_lying:
            status_text = f"Status: Lying Detected (Len: {body_len:.2f})"
            
            # 2단계: 누운 것이 감지되면 얼굴 표정 분석 트리거
            face_results = face_mesh.process(rgb_frame)
            
            if face_results.multi_face_landmarks:
                for face_lms in face_results.multi_face_landmarks:
                    pain_idx, eye_d, mouth_d = analyze_pain_expression(face_lms)
                    pain_text = f"Pain Score: {pain_idx:.1f} (Eye: {eye_d:.2f}, Mouth: {mouth_d:.2f})"
                    
                    # 최종 낙상 판정: 누워있고 + 통증 수치가 검출됨
                    if pain_idx >= 0.5:
                        fall_counter += 1
                        if fall_counter > 15: # 약 0.5초 이상 유지될 때 알람 (오탐 방지)
                            status_text = "⚠️ EMERGENCY: FALL DETECTED! ⚠️"
                    else:
                        fall_counter = max(0, fall_counter - 1)
            else:
                pain_text = "Pain: Face Not Visible (Checking Timer...)"
                # 얼굴이 가려진 경우에 대한 예외 처리 루틴을 여기에 확장 가능
        else:
            fall_counter = max(0, fall_counter - 1)

    # 모니터링 정보 화면 출력
    cv2.putText(frame, status_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255) if "EMERGENCY" in status_text else (0, 255, 0), 2)
    cv2.putText(frame, pain_text, (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    cv2.imshow('Ceiling Fall Detection Prototype', frame)
    
    # 'q' 키를 누르면 종료
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
