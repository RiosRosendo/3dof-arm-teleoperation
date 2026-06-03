import peasy.*;

PeasyCam cam;
float shoulderAngle = 0;  // Ángulo del hombro
float elbowAngle    = 0;  // Ángulo del codo
float wristAngle    = 0;  // Ángulo de la muñeca
float headTilt      = 0;  // Head tilt angle for arm rotation
float armYRotation  = 0;  // Rotación acumulada del brazo
float[] cameraPosition = {0, 0, 0};
float rotationSpeed = 0;  // Velocidad de rotación basada en la inclinación de la cabeza
float deadZone = 3.0;     // Zona muerta para ignorar pequeñas inclinaciones de cabeza
String handState    = "UNKNOWN";  // State of the hand (OPEN, CLOSED, PARTIAL)
color ballColor = color(255, 0, 0);  // Default ball color (red)

// Cube object parameters
PVector smallCubePos = new PVector(-80, 0, 80);  // Position of small cube - left side
PVector largeCubePos = new PVector(80, 0, 40);   // Position of large cube - right side
float smallCubeSize = 15;                       // Size of small cube
float largeCubeSize = 25;                       // Size of large cube
color smallCubeColor = color(0, 100, 255);     // Blue for small cube
color largeCubeColor = color(255, 100, 0);     // Orange for large cube
color floorColor = color(220, 220, 220);       // Light gray color for floor

PShape base, shoulder, upArm, loArm, end;
String dataFile = "/home/rosendorios/Challenge4/arm_angles.txt";
boolean fileRead = false;

void setup() {
  size(1920, 1080, P3D);
  
  // Configurar PeasyCam con una vista mejorada
  cam = new PeasyCam(this, 0, 10, 0, 400);
  cam.setMinimumDistance(200);
  cam.setMaximumDistance(800);
  
  // Establecer una posición inicial de la cámara con mejor ángulo
  cam.rotateX(-0.5);  // Slight downward angle
  cam.rotateY(0.2);   // Slight rotation for perspective
  
  // Guardar la posición inicial de la cámara
  saveCurrentCameraPosition();

  // Cargar los modelos 3D
  base = loadShape("r5.obj");
  shoulder = loadShape("r1.obj");
  upArm = loadShape("r2.obj");
  loArm = loadShape("r3.obj");
  end = loadShape("r4.obj");
}

void draw() {
  background(32);
  smooth();
  lights();
  directionalLight(51, 102, 126, -1, 0, 0);

  fileRead = false;
  try {
    String[] lines = loadStrings(dataFile);
    if (lines != null && lines.length > 0) {
      fileRead = true;
      String[] angles = split(lines[0], ',');
      println("Read from file: " + lines[0]);
      if (angles.length >= 3) {
        // Los ángulos ya vienen en grados, convertir a radianes
        shoulderAngle = radians(float(angles[0]));
        elbowAngle = radians(float(angles[1]));
        wristAngle = radians(float(angles[2]));
        
        // Leer el ángulo de cabeza si está disponible
        if (angles.length >= 4) {
          headTilt = float(angles[3]);
          
          // Calcular velocidad de rotación basada en la inclinación de la cabeza
          // Aplicar zona muerta para evitar movimientos no intencionales
          if (abs(headTilt) < deadZone) {
            // Si la cabeza está casi recta, no rotar
            rotationSpeed = 0;
          } else {
            // Si la cabeza está inclinada, calcular velocidad (mayor inclinación = rotación más rápida)
            // Velocidad reducida para movimiento más suave
            rotationSpeed = map(headTilt, 25, -25, -0.02, 0.02);
          }
          
          // Aplicar la velocidad de rotación para acumular rotación
          armYRotation += rotationSpeed;
        }
        
        // Read claw state if available
        if (angles.length >= 5) {
          float clawState = float(angles[4]);
        }
        
        // Read hand state if available
        if (angles.length >= 6) {
          handState = angles[5];
          println("Hand state: " + handState);
          
          // Set ball color based on hand state
          if (handState.equals("CLOSED")) {
            ballColor = color(255, 0, 0);  // Red when hand is closed
          } else if (handState.equals("OPEN")) {
            ballColor = color(0, 255, 0);  // Green when hand is open
          } else {
            ballColor = color(255, 255, 0);  // Yellow for partial/unknown
          }
        }
      }
    }
  } catch (Exception e) {
    println("Error leyendo ángulos: " + e.getMessage());
  }

  noStroke();
  translate(width/2, height/2);
  scale(6);

  drawGrid();
  drawRobot();
  drawCubes();
  
  cam.beginHUD();
    fill(255);
    textSize(20);
    text("Shoulder: " + nf(degrees(shoulderAngle), 0, 1) + "°", 20, 30);
    text("Elbow:    " + nf(degrees(elbowAngle),    0, 1) + "°", 20, 60);
    text("Wrist:    " + nf(degrees(wristAngle),    0, 1) + "°", 20, 90);
    text("Head Tilt: " + nf(headTilt, 0, 1) + "°", 20, 120);
    text("Arm Y:    " + nf(degrees(armYRotation),  0, 1) + "°", 20, 150);

    fill(255, 0, 255);

    fill(fileRead ? color(0,255,0) : color(255,0,0));
    text("File Status: " + (fileRead ? "OK" : "ERROR - Check console"), 20, 220);

    // Show rotation speed
    String speedDirection = rotationSpeed > 0 ? "RIGHT" : rotationSpeed < 0 ? "LEFT" : "STOPPED";
    fill(rotationSpeed == 0 ? color(255, 255, 255) : 
         rotationSpeed > 0 ? color(0, 255, 0) : color(255, 0, 0));
    text("Rotation: " + speedDirection + " (" + nf(rotationSpeed, 0, 3) + ")", 20, 180);

    // Display hand state info
    fill(handState.equals("CLOSED") ? color(255, 0, 0) : 
         handState.equals("OPEN") ? color(0, 255, 0) : color(255, 255, 0));
    text("Hand: " + handState, 230, 180);

    text("Tilt head to start/stop rotation", 20, height - 50);
    text("Press W/S to manually rotate arm", 20, height - 80);
    text("Press R to reset camera", 20, height - 20);

  cam.endHUD();
}

void drawRobot() {
  pushMatrix();
    fill(color(255, 227, 8));
    rotateZ(PI);
    
    // Base stays static (no rotation applied)
    shape(base);

    // Apply rotation to the shoulder/arm, not the base
    translate(0, 4, 0);
    rotateY(armYRotation);  // Rotate the arm instead of the base
    shape(shoulder);

    // Rest of the arm follows the rotation
    translate(0, 25, 0);
    rotateX(map(degrees(shoulderAngle), 180, 0, -PI/2, PI/2));
    shape(upArm);

    translate(0, 0, 50);
    float elbowDeg = degrees(elbowAngle);
    float elbowRot = map(elbowDeg, 0, 180, 0, PI);
    rotateX(elbowRot);
    shape(loArm);

    translate(0, 0, -50);
    float wristDeg = degrees(wristAngle);
    // Mapeo invertido: 45° → +PI/2, 135° → -PI/2 (espejo)
    float wristRot = map(wristDeg, 45, -90, -PI/2, PI/2);
    rotateX(wristRot);
    shape(end);

    pushMatrix();
      translate(0, 0, 30);
      fill(ballColor);  // Use the ball color based on hand state
      sphere(8);
    popMatrix();
  popMatrix();
}

void drawCubes() {
  pushMatrix();
  
  // Draw small cube
  pushMatrix();
  translate(smallCubePos.x, smallCubePos.y, smallCubePos.z);
  fill(smallCubeColor);
  stroke(255);
  strokeWeight(1);
  box(smallCubeSize);
  
  // Draw a shadow effect beneath the cube
  pushMatrix();
  translate(0, 50 - smallCubePos.y, 0);  // Position at floor level
  fill(0, 0, 0, 80);  // Semi-transparent black
  noStroke();
  ellipse(0, 0, smallCubeSize, smallCubeSize);
  popMatrix();
  
  // Label
  translate(0, -smallCubeSize, 0);
  fill(255);
  popMatrix();
  
  // Draw large cube
  pushMatrix();
  translate(largeCubePos.x, largeCubePos.y, largeCubePos.z);
  fill(largeCubeColor);
  stroke(255);
  strokeWeight(1);
  box(largeCubeSize);
  
  // Draw a shadow effect beneath the cube
  pushMatrix();
  translate(0, 50 - largeCubePos.y, 0);  // Position at floor level
  fill(0, 0, 0, 80);  // Semi-transparent black
  noStroke();
  ellipse(0, 0, largeCubeSize, largeCubeSize);
  popMatrix();
  
  // Label
  translate(0, -largeCubeSize, 0);
  fill(255);
  popMatrix();
  
  popMatrix();
}

void drawGrid() {
  // Floor surface
  pushMatrix();
  
  // Draw a floor plane positioned below the robot
  fill(floorColor);
  stroke(180);
  strokeWeight(0.5);
  
  // Position the floor at y=50 (below the robot base)
  translate(0, 25, 0);
  
  // Draw the floor
  beginShape();
  vertex(-200, 0, -200);
  vertex(200, 0, -200);
  vertex(200, 0, 200);
  vertex(-200, 0, 200);
  endShape(CLOSE);
  
  // Grid lines on the floor
  stroke(180);
  strokeWeight(0.3);
  
  // Draw the grid lines
  for (int i = -200; i <= 200; i += 20) {
    line(i, 0, -200, i, 0, 200);
    line(-200, 0, i, 200, 0, i);
  }
  
  popMatrix();
}

void drawOrigin() {
  // Removed for cleaner look
}

void keyPressed() {
  if (key == 'r' || key == 'R') resetCamera();
  // Manual override still available with keys
  if (key == 'w' || key == 'W') armYRotation += PI/36;
  if (key == 's' || key == 'S') armYRotation -= PI/36;
}

void saveCurrentCameraPosition() {
  cameraPosition[0] = cam.getRotations()[0];
  cameraPosition[1] = cam.getRotations()[1];
  cameraPosition[2] = cam.getRotations()[2];
}

void resetCamera() {
  cam.setRotations(cameraPosition[0], cameraPosition[1], cameraPosition[2]);
  cam.setDistance(400);
}
