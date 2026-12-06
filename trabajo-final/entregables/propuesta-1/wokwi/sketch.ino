#include <DHT.h>

const byte PIN_LLUVIA = 2;
const byte PIN_DHT = 4;
const byte PIN_LED = 8;
const byte PIN_BUZZER = 9;
const float MM_POR_PULSO = 0.2;
const unsigned long ANTIRREBOTE_MS = 25;
const unsigned long MUESTREO_MS = 2500;
const unsigned int FRECUENCIA_HZ = 2000;

DHT dht(PIN_DHT, DHT22);
unsigned long pulsos = 0;
unsigned long ultimoCambio = 0;
unsigned long ultimoMuestreo = 0;
bool contactoLeido = HIGH;
bool contactoEstable = HIGH;
bool alarma = false;

void mostrarLluvia() {
  Serial.print(F("Lluvia="));
  Serial.print(pulsos * MM_POR_PULSO, 2);
  Serial.print(F(" mm | Pulsos="));
  Serial.print(pulsos);
  Serial.print(F(" | Alarma="));
  Serial.println(alarma ? F("SI") : F("NO"));
}

void setup() {
  pinMode(PIN_LLUVIA, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  dht.begin();
  Serial.begin(115200);
  Serial.println(F("Listo. Envie R para reconocer la alarma."));
}

void loop() {
  const unsigned long ahora = millis();
  const bool contacto = digitalRead(PIN_LLUVIA);
  if (contacto != contactoLeido) {
    contactoLeido = contacto;
    ultimoCambio = ahora;
  }
  if (contactoLeido != contactoEstable && ahora - ultimoCambio >= ANTIRREBOTE_MS) {
    contactoEstable = contactoLeido;
    if (contactoEstable == LOW) {
      ++pulsos;
      if (!alarma) {
        alarma = true;
        digitalWrite(PIN_LED, HIGH);
        tone(PIN_BUZZER, FRECUENCIA_HZ);
      }
      Serial.print(F("PULSO | "));
      mostrarLluvia();
    }
  }

  if (Serial.available() && Serial.read() == 'R' && alarma) {
    alarma = false;
    digitalWrite(PIN_LED, LOW);
    noTone(PIN_BUZZER);
    Serial.print(F("REARME | "));
    mostrarLluvia();
  }

  if (ahora - ultimoMuestreo >= MUESTREO_MS) {
    ultimoMuestreo = ahora;
    const float temperatura = dht.readTemperature();
    const float humedad = dht.readHumidity();
    if (isnan(temperatura) || isnan(humedad)) {
      Serial.print(F("DHT22 sin lectura | "));
    } else {
      Serial.print(F("T="));
      Serial.print(temperatura, 1);
      Serial.print(F(" C | HR="));
      Serial.print(humedad, 1);
      Serial.print(F(" % | "));
    }
    mostrarLluvia();
  }
}
