import peasy.*;

PeasyCam cam;
float shoulderAngle = 0;  // Ángulo del hombro
float elbowAngle = 0;     // Ángulo del codo

PShape base, shoulder, upArm, loArm, end;
String dataFile = "../arm_angles.txt";  // Archivo para leer los ángulos

void setup() {
  size(1920, 1080, P3D);
  
  // Configurar PeasyCam con una vista inicial más adecuada
  cam = new PeasyCam(this, 400);
  cam.setMinimumDistance(200);
  cam.setMaximumDistance(800);
  
  // Establecer la posición inicial de la cámara
  cam.rotateX(0);
  cam.rotateY(0);
  cam.rotateZ(0);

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

  // Leer los ángulos del archivo
  try {
    String[] lines = loadStrings(dataFile);
    if (lines != null && lines.length > 0) {
      String[] angles = split(lines[0], ',');
      if (angles.length == 2) {
        // Los ángulos ya vienen en grados, convertir a radianes
        shoulderAngle = radians(float(angles[0]));
        elbowAngle = radians(float(angles[1]));
      }
    }
  } catch (Exception e) {
    println("Error leyendo ángulos: " + e.getMessage());
  }

  noStroke();
  translate(width/2, height/2);  // Centrar el brazo
  scale(6);  // Ajustar el tamaño del brazo

  // Dibujar una cuadrícula para referencia
  drawGrid();
  drawOrigin();
  drawRobot();
  
  // Mostrar los ángulos en pantalla para debugging
  cam.beginHUD();
  fill(255);
  textSize(20);
  text("Shoulder: " + nf(degrees(shoulderAngle), 0, 1) + "°", 20, 30);
  text("Elbow: " + nf(degrees(elbowAngle), 0, 1) + "°", 20, 60);
  cam.endHUD();
}

void drawRobot() {
  pushMatrix();
  fill(color(255, 227, 8));

  // Voltear el robot 180 grados
  rotateZ(PI);
  
  // Base
  shape(base);

  // Hombro - Sin rotación
  translate(0, 4, 0);
  shape(shoulder);

  // Brazo superior - Rotación en X para el movimiento del codo
  translate(0, 25, 0);
  rotateX(radians(90));  // Posición inicial horizontal
  rotateX(elbowAngle);   // Aplicar el ángulo del codo
  shape(upArm);

  // Brazo inferior - Movimiento inverso al brazo superior
  translate(0, 0, 50);
  rotateX(-elbowAngle);  // Invertir el ángulo para el brazo inferior
  shape(loArm);

  // Efector final - Mantener orientación relativa al brazo inferior
  translate(0, 0, -50);
  rotateX(-elbowAngle);  // Mantener la misma orientación que el brazo inferior
  shape(end);
  
  popMatrix();
}

void drawOrigin() {
  pushMatrix();
  translate(0, 0, 0);
  fill(255, 0, 0);
  sphere(5);
  popMatrix();
}

void drawGrid() {
  stroke(100);
  strokeWeight(0.5);
  
  // Dibujar cuadrícula horizontal
  for (int i = -100; i <= 100; i += 20) {
    line(i, 0, -100, i, 0, 100);
    line(-100, 0, i, 100, 0, i);
  }
  
  // Ejes principales
  strokeWeight(2);
  stroke(255, 0, 0); // X - Rojo
  line(0, 0, 0, 100, 0, 0);
  stroke(0, 255, 0); // Y - Verde
  line(0, 0, 0, 0, 100, 0);
  stroke(0, 0, 255); // Z - Azul
  line(0, 0, 0, 0, 0, 100);
  
  noStroke();
}