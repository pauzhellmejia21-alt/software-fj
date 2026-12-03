# Software FJ – Sistema Integral de Gestión de Clientes, Servicios y Reservas

Proyecto del curso Programación (213023), UNAD – Fase 4, Anexo 3.
Sin bases de datos: todo se maneja con objetos y listas; el único archivo que se escribe es `software_fj.log`.

## Estructura

```
Software_FJ_Proyecto/
├── main.py                  # Punto de entrada (menú interactivo)
├── README.md
├── Software_FJ_Cuaderno.ipynb  # Cuaderno de demostración de las validaciones
└── software_fj/
    ├── excepciones.py       # Excepciones personalizadas
    ├── validaciones.py      # Validadores reutilizables (NaN, infinitos, booleanos, rangos)
    ├── registro.py          # Configuración del log
    ├── entidades.py         # Entidad (abstracta) y Cliente
    ├── servicios.py         # Servicio (abstracta), ReservaSala, AlquilerEquipo, AsesoriaEspecializada
    ├── reservas.py          # Reserva (confirmar, cancelar, procesar)
    ├── sistema.py           # SistemaSoftwareFJ: listas internas y búsquedas
    ├── pruebas.py           # 18 operaciones de demostración + 24 pruebas de validación
    └── menu.py              # Menú interactivo
```

## Ejecución

Requiere Python 3.9 o superior.

```bash
python main.py        # En Windows también: py main.py
```

La opción **10** del menú ejecuta las 18 operaciones automáticas (válidas e inválidas) y la **11** las pruebas de validación reforzada. Los eventos y errores quedan en `software_fj.log`.

## Requisitos del Anexo 3 y dónde están

| Requisito | Dónde |
|---|---|
| Clase abstracta general | `Entidad` (`entidades.py`) |
| Cliente con validaciones y encapsulación | `Cliente` (`entidades.py`) |
| Servicio abstracto + 3 especializados | `servicios.py` |
| Polimorfismo (métodos sobrescritos) | `validar_parametros`, `calcular_subtotal`, `describir` |
| Reserva (cliente, servicio, duración, estado) | `reservas.py` |
| Métodos sobrecargados | `calcular_costo`, `calcular_costo_con_impuesto`, `calcular_costo_con_descuento`, `calcular_costo_total` |
| Excepciones personalizadas | `excepciones.py` (7 clases) |
| try/except/else/finally | `pruebas.py` (`ejecutar`) y `Reserva.procesar` |
| Encadenamiento de excepciones | `raise ... from error` en `Servicio.__init__` y `Reserva.procesar` |
| Archivo de logs | `software_fj.log` |
| 10 o más operaciones | 18 en `pruebas.py` |

**Nota sobre sobrecarga:** Python no sobrecarga métodos por tipo o cantidad de parámetros como Java o C++. Aquí se ofrecen variantes con distinto nombre y parámetros opcionales para el mismo cálculo.

## Ajustes de validación (versión revisada)

- **Números seguros:** `validar_numero` (en `validaciones.py`) rechaza booleanos, textos, `NaN` e infinitos en tarifa, duración, impuesto, descuento y costo. `validar_entero` rechaza booleanos y decimales en capacidad, cantidad y unidades.
- **Rangos:** impuesto entre 0 y 1 (0 %–100 %); descuento en [0, 1) (un 100 % dejaría costo cero).
- **Costo:** debe ser positivo y finito. Se calcula y valida *antes* de consumir inventario, guardar el costo o cambiar el estado; si algo falla, la reserva conserva su estado anterior. `Reserva.costo` y `Reserva.estado` son propiedades que validan lo que se les asigna.
- **Disponibilidad:** `Reserva._verificar_disponibilidad()` se ejecuta al crear, confirmar y procesar (servicio deshabilitado después de crear la reserva, o inventario consumido por otra reserva).
- **Teléfono:** se rechazan las letras en lugar de eliminarlas. Solo se aceptan dígitos y separadores (espacios, `-`, `.`, paréntesis, `+` inicial), con 7 a 15 dígitos, y debe ingresarse como texto.
- **Pruebas:** la opción **10** conserva las 18 operaciones (10 exitosas, 8 errores controlados). La opción **11** ejecuta 24 pruebas de validación (2 exitosas, 22 rechazos controlados, 0 errores inesperados).

## Relación con el trabajo grupal

_(Completar: indicar qué parte del proyecto grupal corresponde a cada integrante y cómo se relaciona el cuaderno `Software_FJ_Cuaderno.ipynb` con este repositorio.)_
