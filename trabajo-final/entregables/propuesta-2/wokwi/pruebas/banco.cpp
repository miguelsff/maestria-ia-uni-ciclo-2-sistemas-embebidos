// Ensayo del .ino sin AVR. Se sustituyen solo las entradas/salidas y el reloj.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
using std::isnan;
using byte = unsigned char;
using __FlashStringHelper = char;
#define F(x) x
enum { LOW = 0, HIGH = 1, INPUT_PULLUP, OUTPUT, CHANGE, DHT22 };

unsigned long relojMs = 0;
unsigned long relojUs = 0;
int contacto = HIGH, angulo = -1, vecesCierre = 0, tonosEmitidos = 0;
float aire, humedad;
void (*interrupcion)() = nullptr;
unsigned long millis() { return relojMs; }
unsigned long micros() { return relojUs & ~3UL; } // Resolución de micros() en el Uno a 16 MHz.
int digitalRead(int) { return contacto; }
int digitalPinToInterrupt(int pin) { return pin; }
void attachInterrupt(int pin, void (*f)(), int flanco) {
  if (pin != 2 || flanco != CHANGE) std::abort();
  interrupcion = f;
}
void pinMode(int, int) {}
void noInterrupts() {}
void interrupts() {}
void tone(int pin, unsigned int frecuencia, unsigned long duracion) {
  if (pin != 8 || frecuencia == 0 || duracion != 500) std::abort();
  ++tonosEmitidos;
}
struct {
  void begin(int) {}
  void print(const char* v) { std::printf("%s", v); }
  template<class T> void print(T n) { std::printf("%ld", static_cast<long>(n)); }
  void print(float n, byte d) { std::printf("%.*f", int(d), double(n)); }
  void println() { std::putchar('\n'); }
  template<class T> void println(T v) { print(v); println(); }
} Serial;
struct OneWire { explicit OneWire(int pin) { if (pin != 4) std::abort(); } };
struct DallasTemperature {
  explicit DallasTemperature(OneWire*) {}
  void begin() {}
  void setResolution(int bits) { if (bits != 12) std::abort(); }
  void requestTemperatures() {}
  float getTempCByIndex(int) { return aire; }
};
struct DHT {
  DHT(int pin, int tipo) { if (pin != 5 || tipo != DHT22) std::abort(); }
  void begin() {}
  float readHumidity() { return humedad; }
};
struct Servo {
  void attach(int pin) { if (pin != 9) std::abort(); }
  void write(int valor) { angulo = valor; if (valor == 90) ++vecesCierre; }
};

#include "../sketch.ino"

void fijarTiempo(unsigned long us) { relojUs = us; relojMs = us / 1000UL; }

// Cada fila contiene tiempo en us, nivel del pin (-1 = sin cambio) y entrega de INT0.
// Durante el bloqueo se sigue atendiendo la interrupción de D2.
int reproducirTraza(unsigned long fin, unsigned long bloquearDesde, unsigned long bloquearHasta) {
  aire = 10; humedad = 60; contacto = LOW;
  setup();
  unsigned long t, sondeo = 1000UL;
  int nivel, atender;
  while (std::scanf("%lu %d %d", &t, &nivel, &atender) == 3) {
    if (t < relojUs || t > fin) std::abort();
    while (sondeo < t) {
      fijarTiempo(sondeo);
      if (sondeo < bloquearDesde || sondeo >= bloquearHasta) loop();
      sondeo += 1000UL;
    }
    fijarTiempo(t);
    if (nivel >= 0) contacto = nivel;
    if (atender) interrupcion();
  }
  while (sondeo <= fin) {
    fijarTiempo(sondeo);
    if (sondeo < bloquearDesde || sondeo >= bloquearHasta) loop();
    sondeo += 1000UL;
  }
  return 0;
}

int main(int argc, char** argv) {
  if (argc == 5 && !std::strcmp(argv[1], "--traza"))
    return reproducirTraza(std::strtoul(argv[2], nullptr, 10), std::strtoul(argv[3], nullptr, 10),
                           std::strtoul(argv[4], nullptr, 10));
  setup();
  char t[32], hr[32];
  int pulsaciones;
  while (std::scanf("%31s %31s %d", t, hr, &pulsaciones) == 3) {
    aire = std::strtof(t, nullptr);
    humedad = std::strtof(hr, nullptr);
    // Cada vuelco incluye cinco flancos al pulsar y otros cinco al soltar.
    for (int ms = 1; ms <= 30000; ++ms) {
      fijarTiempo(relojUs + 1000UL);
      int desde = ms - 1000;
      if (desde >= 0 && desde / 300 < pulsaciones) {
        int fase = desde % 300;
        if (fase < 5 || (fase >= 100 && fase < 105)) {
          contacto = !contacto;
          interrupcion();
        }
      }
      loop();
    }
    std::printf("SALIDA_PC servo_deg=%d cierres=%d tonos=%d\n", angulo, vecesCierre, tonosEmitidos);
  }
}
