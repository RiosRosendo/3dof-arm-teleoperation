import cv2
import mediapipe as mp
import numpy as np
import json
import os
import math

# Initialize MediaPipe Pose and Face Mesh
mp_pose = mp.solutions.pose
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

# Initialize MediaPipe Pose, Face Mesh and Hands
mp_pose = mp.solutions.pose
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands

pose = mp_pose.Pose(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    model_complexity=1
)

# Initialize Face Mesh for head tilt detection
face_mesh = mp_face_mesh.FaceMesh(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    max_num_faces=1
)

mp_draw = mp.solutions.drawing_utils

# Initialize Hands to detect both hands simultaneously
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,  # Track both hands
    model_complexity=0,  # Low complexity for stability
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Intentar abrir la cámara de la laptop
print("Intentando abrir la cámara de la laptop...")
cap = cv2.VideoCapture(0)  # Intenta con la primera cámara

if not cap.isOpened():
    print("No se pudo abrir la cámara 0, intentando con la cámara 1...")
    cap = cv2.VideoCapture(1)  # Intenta con la segunda cámara

if not cap.isOpened():
    print("Error: No se pudo abrir ninguna cámara")
    print("Por favor, verifica que:")
    print("1. La cámara de tu laptop esté funcionando")
    print("2. No haya otro programa usando la cámara")
    print("3. Tengas los permisos necesarios")
    exit()

# Configurar la resolución de la cámara
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Verificar que la cámara funcione correctamente
ret, frame = cap.read()
if not ret:
    print("Error: No se pudo leer un frame de la cámara")
    exit()

print("Cámara inicializada correctamente")
print("Presiona ESC para salir")

# Archivo para compartir datos con Processing
data_file = "./brazo/arm_angles.txt"  # Make sure this is in the right location for Processing to find

def calculate_angle(a, b, c):
    """Calcula el ángulo entre tres puntos"""
    a = np.array([a.x, a.y])
    b = np.array([b.x, b.y])
    c = np.array([c.x, c.y])

    ba = a - b
    bc = c - b

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))

    return np.degrees(angle)

def calculate_head_tilt(face_landmarks):
    """Calculate head tilt angle from face landmarks"""
    if not face_landmarks:
        return 0

    # Key points for head tilt (horizontal line across eyes)
    # Using outer eye corners
    left_eye = face_landmarks.landmark[33]  # Left eye outer corner
    right_eye = face_landmarks.landmark[263]  # Right eye outer corner

    # Calculate angle of head tilt
    dx = right_eye.x - left_eye.x
    dy = right_eye.y - left_eye.y

    # Calculate angle in degrees (0 is level, negative is left tilt, positive is right tilt)
    angle = math.degrees(math.atan2(dy, dx))

    # Normalize to -25 to 25 degrees range and map to robot arm rotation
    # Smoothing the angles
    tilt_angle = max(-25, min(25, angle))

    return tilt_angle

def detect_hand_open_closed(hand_landmarks):
    """Simple function to detect if hand is open or closed"""
    if not hand_landmarks:
        return "UNKNOWN", 0.5

    # Get fingertip landmarks
    index_tip = hand_landmarks.landmark[8]
    middle_tip = hand_landmarks.landmark[12]
    ring_tip = hand_landmarks.landmark[16]
    pinky_tip = hand_landmarks.landmark[20]

    # Get palm center point (middle of palm)
    wrist = hand_landmarks.landmark[0]
    middle_palm = hand_landmarks.landmark[9]  # Middle finger MCP joint

    # Calculate distance from fingertips to palm center
    palm_center_x = middle_palm.x
    palm_center_y = middle_palm.y

    # Measure finger extension (distance from fingertips to palm)
    finger_extensions = []
    for tip in [index_tip, middle_tip, ring_tip, pinky_tip]:
        distance = math.sqrt((tip.x - palm_center_x)**2 + (tip.y - palm_center_y)**2)
        finger_extensions.append(distance)

    # Calculate average extension
    avg_extension = sum(finger_extensions) / len(finger_extensions)

    # Calculate a reference distance (wrist to middle knuckle)
    # This helps adapt to different hand sizes and distances from camera
    reference_distance = math.sqrt((wrist.x - middle_palm.x)**2 + (wrist.y - middle_palm.y)**2)

    # Calculate normalized extension ratio
    extension_ratio = avg_extension / reference_distance if reference_distance > 0 else 0

    # Define thresholds for open/closed
    # These values can be adjusted based on testing
    open_threshold = 0.6
    closed_threshold = 0.4

    # Determine hand state
    if extension_ratio > open_threshold:
        hand_state = "OPEN"
        openness = 1.0
    elif extension_ratio < closed_threshold:
        hand_state = "CLOSED"
        openness = 0.0
    else:
        hand_state = "PARTIAL"
        # Calculate partial openness
        openness = (extension_ratio - closed_threshold) / (open_threshold - closed_threshold)
        openness = max(0, min(1, openness))

    # Print debug info
    print(f"Hand extension ratio: {extension_ratio:.2f}, State: {hand_state}")

    return hand_state, openness

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    # Keep the original frame for processing
    original_frame = frame.copy()

    # Convert unflipped image to RGB for detection
    rgb_frame = cv2.cvtColor(original_frame, cv2.COLOR_BGR2RGB)

    # Process pose detection on the unflipped image
    pose_results = pose.process(rgb_frame)

    # Process face mesh for head tilt detection
    face_results = face_mesh.process(rgb_frame)

    # Process hands for right hand detection
    hands_results = hands.process(rgb_frame)

    # Now flip the frame horizontally for display only (mirror effect)
    display_frame = cv2.flip(frame, 1)
    h, w, _ = display_frame.shape

    # Valores predeterminados de los ángulos
    shoulder_angle = 90.0    # Valor predeterminado
    elbow_angle = 90.0       # Valor predeterminado
    wrist_angle = 90.0       # Valor predeterminado
    head_tilt = 0.0          # Default head tilt angle

    # Default hand values
    hand_state = "UNKNOWN"   # Default hand state
    claw_state = 0.5         # Default claw value (0=closed, 1=open)

    # Get head tilt if face is detected
    if face_results.multi_face_landmarks:
        head_tilt = calculate_head_tilt(face_results.multi_face_landmarks[0])

        # Draw landmarks for debugging (only some key points)
        face_landmarks = face_results.multi_face_landmarks[0]

        # Draw eyes line to visualize head tilt
        left_eye = face_landmarks.landmark[33]
        right_eye = face_landmarks.landmark[263]

        left_eye_pos = (w - int(left_eye.x * w), int(left_eye.y * h))
        right_eye_pos = (w - int(right_eye.x * w), int(right_eye.y * h))

        # Draw line between eyes to show tilt
        cv2.line(display_frame, left_eye_pos, right_eye_pos, (0, 255, 0), 2)

        # Display head tilt value
        cv2.putText(display_frame, f"Head Tilt: {head_tilt:.1f}°",
                    (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # Procesar resultados de pose si están disponibles
    if pose_results.pose_landmarks:
        # Extract arm joint positions from the pose (right arm)
        right_shoulder = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        right_elbow = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_ELBOW]
        right_wrist = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_WRIST]
        right_hip = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_HIP]

        # Calcular ángulo del hombro (entre cadera, hombro y codo)
        shoulder_angle = calculate_angle(right_hip, right_shoulder, right_elbow)

        # Calcular ángulo del codo (entre hombro, codo y muñeca)
        elbow_angle = calculate_angle(right_shoulder, right_elbow, right_wrist)

        # Fix elbow angle mapping:
        # We want smaller values when arm is bent, larger values when extended
        # 180 degrees is fully extended, 0 degrees is fully bent
        # MediaPipe gives angles from 0-180, we'll invert it if needed

        # If angle is too large when arm is flexed, uncomment this line:
        # elbow_angle = 180 - elbow_angle

        # Print angles for debugging
        print(f"Raw elbow angle: {elbow_angle:.1f}°")

        # FINGER-BASED WRIST CONTROL
        try:
            # Focus specifically on index finger tracking
            if mp_pose.PoseLandmark.RIGHT_INDEX.value < len(pose_results.pose_landmarks.landmark):
                right_index = pose_results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_INDEX.value]

                # Calculate finger position relative to wrist
                # This creates a more intuitive control - like pointing a remote
                relative_y = right_index.y - right_wrist.y
                relative_x = right_index.x - right_wrist.x

                # Calculate normalized finger direction vector
                finger_length = math.sqrt(relative_x**2 + relative_y**2)

                if finger_length > 0.02:  # Ensure we have meaningful movement
                    # Calculate angle from finger direction
                    # 0 = pointing down, 90 = level, 180 = pointing up
                    finger_angle = math.degrees(math.atan2(-relative_y, abs(relative_x)))

                    # Map to 0-180 range with constraints
                    wrist_angle = max(0, min(180, finger_angle + 90))
                else:
                    # Default to level if finger is too close to wrist
                    wrist_angle = 90

                # Determine wrist direction for visual feedback
                if wrist_angle < 60:
                    wrist_direction = "DOWN"
                elif wrist_angle > 120:
                    wrist_direction = "UP"
                else:
                    wrist_direction = "LEVEL"

                # Print debugging info
                print(f"Finger vector: x={relative_x:.3f}, y={relative_y:.3f}")
                print(f"Calculated wrist angle: {wrist_angle:.1f}°")
                print(f"Wrist direction: {wrist_direction}")

                # Draw visual indicators for finger tracking
                index_pos_mirror = (w - int(right_index.x * w), int(right_index.y * h))
                wrist_pos_mirror = (w - int(right_wrist.x * w), int(right_wrist.y * h))

                # Draw the finger tracker with a very visible marker
                cv2.circle(display_frame, index_pos_mirror, 12, (0, 255, 255), -1)  # Yellow circle

                # Draw a line showing the pointing direction
                cv2.line(display_frame,
                         wrist_pos_mirror,
                         index_pos_mirror,
                         (255, 255, 0), 4)  # Thick yellow line

                # Add clear angle indicator
                cv2.putText(display_frame, f"{wrist_direction} ({wrist_angle:.1f}°)",
                            (wrist_pos_mirror[0] + 20, wrist_pos_mirror[1]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            else:
                # Fallback if index finger not detected
                wrist_angle = 90  # Neutral
                wrist_direction = "NEUTRAL"
        except Exception as e:
            print(f"Error in wrist tracking: {e}")
            wrist_angle = 90  # Fallback to neutral
            wrist_direction = "ERROR"

        # Draw only necessary landmarks - just a few key points without lines
        if pose_results.pose_landmarks:
            # Only draw the key arm points (shoulder, elbow, wrist)
            h, w, _ = frame.shape
            shoulder_pos_mirror = (w - int(right_shoulder.x * w), int(right_shoulder.y * h))
            elbow_pos_mirror = (w - int(right_elbow.x * w), int(right_elbow.y * h))
            wrist_pos_mirror = (w - int(right_wrist.x * w), int(right_wrist.y * h))

            # Draw just the key points without connecting lines
            cv2.circle(display_frame, shoulder_pos_mirror, 8, (0, 0, 255), -1)  # Shoulder (red)
            cv2.circle(display_frame, elbow_pos_mirror, 8, (0, 255, 0), -1)     # Elbow (green)
            cv2.circle(display_frame, wrist_pos_mirror, 8, (255, 0, 0), -1)     # Wrist (blue)

    # Process hands to find the RIGHT HAND for claw control based on handedness
    right_hand_found = False

    # Add check to ensure hands_results.multi_hand_landmarks is not None before iterating
    if hands_results.multi_hand_landmarks:
        for i, hand_landmarks in enumerate(hands_results.multi_hand_landmarks):
            if i < len(hands_results.multi_handedness):
                # Get handedness from MediaPipe
                handedness = hands_results.multi_handedness[i].classification[0].label
                confidence = hands_results.multi_handedness[i].classification[0].score

                # Only process the actual right hand based on MediaPipe's classification
                if handedness == "Right":
                    right_hand_found = True
                    print(f"Detected actual RIGHT hand with confidence: {confidence:.2f}")

                    # Detect if hand is open or closed
                    right_hand_state, right_claw_state = detect_hand_open_closed(hand_landmarks)

                    # Draw hand landmarks on display frame with green color
                    mp_drawing.draw_landmarks(
                        display_frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),  # Green
                        mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=2)  # Yellow
                    )

                    # Show hand state
                    state_color = (0, 255, 0) if right_hand_state == "OPEN" else (0, 0, 255) if right_hand_state == "CLOSED" else (255, 255, 0)
                    cv2.putText(display_frame, f"RIGHT Hand: {right_hand_state}",
                              (10, h - 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, state_color, 2)

                    # Use right hand state for claw control
                    hand_state = right_hand_state
                    claw_state = right_claw_state

                    break  # Stop after finding actual right hand

    # Add clear instructions
    cv2.putText(display_frame, "Control Instructions:", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(display_frame, "1. RIGHT ARM controls robot movement", (30, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(display_frame, "2. Use your RIGHT HAND open/close for claw control", (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(display_frame, "3. Tilt head to rotate robot base", (30, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Guardar los ángulos y estado de la mano en un archivo de texto simple
    try:
        with open(data_file, 'w') as f:
            f.write(f"{shoulder_angle:.1f},{elbow_angle:.1f},{wrist_angle:.1f},{head_tilt:.1f},{claw_state:.2f},{hand_state}")
        # Print to console so we know data is being written
        print(f"Wrote to {data_file}: {shoulder_angle:.1f},{elbow_angle:.1f},{wrist_angle:.1f},{head_tilt:.1f},{claw_state:.2f},{hand_state}")
    except Exception as e:
        print(f"Error guardando ángulos: {e}")

    # Display angles on screen with a cleaner display
    cv2.putText(display_frame, f"Shoulder: {shoulder_angle:.1f}°",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(display_frame, f"Elbow: {elbow_angle:.1f}°",
                (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(display_frame, f"Wrist: {wrist_angle:.1f}°",
                (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # Simple indication of arm state
    arm_state = "EXTENDED" if elbow_angle > 150 else "FLEXED" if elbow_angle < 90 else "NEUTRAL"
    cv2.putText(display_frame, f"Arm: {arm_state}",
                (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

    # Add head tilt to display with instructions
    cv2.putText(display_frame, "Tilt your head to rotate arm",
                (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    # Press ESC instruction at bottom
    cv2.putText(display_frame, "Press ESC to exit",
                (10, display_frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    # Show webcam feed with marked points
    cv2.imshow("Arm Tracking", display_frame)

    # Si se presiona ESC (código 27), salir del bucle
    if cv2.waitKey(1) & 0xFF == 27:
        print("Cerrando la aplicación...")
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()

# Eliminar el archivo de datos al cerrar
try:
    os.remove(data_file)
except:
    pass
