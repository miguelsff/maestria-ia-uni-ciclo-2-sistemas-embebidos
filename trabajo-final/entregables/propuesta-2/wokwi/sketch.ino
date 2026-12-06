// Imata. Tres instrumentos exteriores; 30 s de simulación representan una hora.
#include <OneWire.h>
#include <DallasTemperature.h>
#include <DHT.h>
#include <Servo.h>
#include <math.h>

const byte PIN_LLUVIA = 2, PIN_TEMP = 4, PIN_HR = 5, PIN_TONO = 8, PIN_SERVO = 9;
const float UMBRAL = 0.30282955f;
OneWire bus(PIN_TEMP);
DallasTemperature termometro(&bus);
DHT higrometro(PIN_HR, DHT22);
Servo ventana;

volatile unsigned int pulsos = 0;
volatile byte nivelContacto = HIGH;
volatile unsigned long desdeNivelUs = 0;
volatile bool vuelcoHabilitado = false;
unsigned long ultimoSondeoMs = 0;
unsigned long inicioMs, intervalo = 1;
byte muestras = 0, nT = 0, nHR = 0, validos = 0, posicion = 0, tonos = 0;
float sumaT = 0, sumaHR = 0, temperaturas[6];
unsigned int vuelcos[6];
bool cerrada = false, huboFrio = false;

// 50 ms abierto habilitan un vuelco; 10 ms cerrado lo confirman, una sola vez.
// Al llegar un flanco también se valida el nivel anterior: el termómetro puede
// mantener ocupado el loop mientras un contacto se cierra y vuelve a abrir.
void cambioContacto() {
  byte nivel = digitalRead(PIN_LLUVIA);
  unsigned long ahora = micros();
  unsigned long duracion = ahora - desdeNivelUs;
  if (nivelContacto == HIGH && duracion >= 50000UL) vuelcoHabilitado = true;
  if (nivelContacto == LOW && duracion >= 10000UL && vuelcoHabilitado) {
    ++pulsos;
    vuelcoHabilitado = false;
  }
  if (nivel != nivelContacto) {
    nivelContacto = nivel;
    desdeNivelUs = ahora;
  }
}

float riesgoHelada(float T, float cambio2h, float HR, float lluvia6h) {
  float z = 3.91332925f - 1.19910573f*T - 0.31348697f*cambio2h
            - 0.04315348f*HR - 0.26539006f*lluvia6h;
  return 1.0f / (1.0f + expf(-z));
}

void valor(float x, byte decimales) {
  if (isnan(x)) Serial.print(F("NA"));
  else Serial.print(x, decimales);
}

// Se llama solo en la transición abierta -> cerrada. El instante de orden
// precede a servo.write(), al tono y a toda impresión del resultado.
unsigned long cerrar(const __FlashStringHelper *motivo) {
  unsigned long ordenUs = micros();
  ventana.write(90);
  tone(PIN_TONO, 1800, 500);
  ++tonos;
  cerrada = true;
  Serial.print(F("CIERRE motivo=")); Serial.print(motivo);
  Serial.print(F(" i=")); Serial.print(intervalo);
  Serial.print(F(" orden_us=")); Serial.println(ordenUs);
  return ordenUs;
}

void leerSensores() {
  termometro.requestTemperatures();
  float t = termometro.getTempCByIndex(0);
  if (t >= -55 && t <= 125) {
    sumaT += t;
    ++nT;
    if (t <= 0) {
      huboFrio = true;
      if (!cerrada) cerrar(F("frio_presente"));
    }
  } else t = NAN;  // Incluye la indicación de desconexión de DallasTemperature.

  float hr = higrometro.readHumidity();
  if (hr >= 0 && hr <= 100) { sumaHR += hr; ++nHR; }
  else hr = NAN;
  ++muestras;
  Serial.print(F("MUESTRA i=")); Serial.print(intervalo);
  Serial.print(F(" n=")); Serial.print(muestras);
  Serial.print(F(" T_C=")); valor(t, 4);
  Serial.print(F(" HR_pct=")); valor(hr, 4);
  Serial.println();
}

void terminarIntervalo() {
  noInterrupts();
  unsigned int cantidad = pulsos;
  pulsos = 0;
  interrupts();
  float t = nT == 5 ? sumaT / 5 : NAN;
  float hr = nHR == 5 ? sumaHR / 5 : NAN;
  temperaturas[posicion] = t;
  vuelcos[posicion] = cantidad;
  float delta = NAN, lluvia6h = NAN, riesgo = NAN, latenciaMs = NAN;
  const __FlashStringHelper *motivo;

  if (isnan(t) || isnan(hr)) {
    validos = 0;
    motivo = F("lectura_invalida");
  } else {
    if (validos < 6) ++validos;
    motivo = F("historial_incompleto");
  }
  if (huboFrio) motivo = F("frio_presente");
  if (validos == 6 && !huboFrio) {
    delta = t - temperaturas[(posicion + 4) % 6];
    unsigned long total = 0;
    for (byte j = 0; j < 6; ++j) total += vuelcos[j];
    lluvia6h = total * 0.1f;
    unsigned long listoUs = micros();  // Las cuatro entradas ya están disponibles.
    riesgo = riesgoHelada(t, delta, hr, lluvia6h);
    if (riesgo >= UMBRAL) {
      motivo = F("riesgo_previsto");
      if (!cerrada) latenciaMs = (cerrar(motivo) - listoUs) / 1000.0f;
    } else motivo = F("riesgo_bajo");
  }
  Serial.print(F("RESUMEN i=")); Serial.print(intervalo);
  Serial.print(F(" T_C=")); valor(t, 4);
  Serial.print(F(" HR_pct=")); valor(hr, 4);
  Serial.print(F(" pulsos=")); Serial.print(cantidad);
  Serial.print(F(" lluvia_mm=")); valor(cantidad * 0.1f, 4);
  Serial.print(F(" validos=")); Serial.print(validos);
  Serial.print(F(" cambio2h_C=")); valor(delta, 4);
  Serial.print(F(" lluvia6h_mm=")); valor(lluvia6h, 4);
  Serial.print(F(" riesgo=")); valor(riesgo, 6);
  Serial.print(F(" motivo=")); Serial.print(motivo);
  Serial.print(F(" servo_deg=")); Serial.print(cerrada ? 90 : 0);
  Serial.print(F(" tonos=")); Serial.print(tonos);
  Serial.print(F(" latencia_ms=")); valor(latenciaMs, 3);
  Serial.println();
  posicion = (posicion + 1) % 6;
  muestras = nT = nHR = 0;
  sumaT = sumaHR = 0;
  huboFrio = false;
}

void anunciarIntervalo() {
  Serial.print(F("INICIO i=")); Serial.println(intervalo);
}

void setup() {
  Serial.begin(115200);
  termometro.begin();
  termometro.setResolution(12);
  higrometro.begin();
  ventana.write(0);
  ventana.attach(PIN_SERVO);
  pinMode(PIN_TONO, OUTPUT);
  pinMode(PIN_LLUVIA, INPUT_PULLUP);
  nivelContacto = digitalRead(PIN_LLUVIA);
  desdeNivelUs = micros();
  attachInterrupt(digitalPinToInterrupt(PIN_LLUVIA), cambioContacto, CHANGE);
  inicioMs = millis();
  anunciarIntervalo();
}

void loop() {
  unsigned long ahoraMs = millis();
  if (ahoraMs != ultimoSondeoMs) {
    ultimoSondeoMs = ahoraMs;
    noInterrupts();
    cambioContacto();  // Confirma el nivel estable aunque ya no lleguen flancos.
    interrupts();
  }
  unsigned long transcurrido = ahoraMs - inicioMs;
  if (muestras < 5 && transcurrido >= 15000UL + 3000UL * muestras) leerSensores();
  if (transcurrido >= 30000UL) {
    terminarIntervalo();
    inicioMs += 30000UL;
    ++intervalo;
    anunciarIntervalo();
  }
}
