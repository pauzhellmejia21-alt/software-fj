"""Simulación de 18 operaciones completas (válidas e inválidas) y 24 pruebas
de validación reforzada (NaN, infinitos, booleanos, rangos y disponibilidad)."""

import math

from .entidades import Cliente
from .excepciones import ErrorSistema
from .registro import logger
from .servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala
from .sistema import SistemaSoftwareFJ


def ejecutar_operacion(resumen, numero, descripcion, accion):
    """Corre una operación con try/except/else/finally y cuenta los resultados."""
    print(f"\nOPERACIÓN {numero}: {descripcion}")
    try:
        resultado = accion()
        print("RESULTADO:", resultado if resultado is not None else "Operación realizada.")
        logger.info("Operación %s exitosa: %s", numero, descripcion)
        resumen["exitosas"] += 1
    except ErrorSistema as error:  # errores propios, ya previstos
        print("ERROR CONTROLADO:", error)
        logger.error("Operación %s fallida: %s", numero, error)
        resumen["controlados"] += 1
    except Exception as error:  # cualquier otro error imprevisto
        print("ERROR INESPERADO CONTROLADO:", error)
        logger.exception("Error inesperado en operación %s.", numero)
        resumen["inesperados"] += 1
    else:
        print("ESTADO: La operación terminó sin excepciones.")
    finally:
        print("FIN: La aplicación continúa funcionando.")


def imprimir_resumen(resumen):
    print(f"\nRESULTADO DE LAS PRUEBAS: {resumen['exitosas']} exitosas, "
          f"{resumen['controlados']} errores controlados, "
          f"{resumen['inesperados']} errores inesperados.")


def ejecutar_pruebas():
    """Ejecuta las operaciones de demostración; ningún error detiene el programa."""
    sistema = SistemaSoftwareFJ()
    resumen = {"exitosas": 0, "controlados": 0, "inesperados": 0}
    print("=" * 72)
    print(" SOFTWARE FJ - SISTEMA INTEGRAL DE CLIENTES, SERVICIOS Y RESERVAS")
    print("=" * 72)

    def ejecutar(numero, descripcion, accion):
        ejecutar_operacion(resumen, numero, descripcion, accion)

    # --- Clientes ---
    ejecutar(1, "Registrar un cliente válido", lambda: sistema.registrar_cliente(
        Cliente("C001", "Laura Gómez", "laura@gmail.com", "3001234567")).mostrar_informacion())
    ejecutar(2, "Registrar un segundo cliente válido", lambda: sistema.registrar_cliente(
        Cliente("C002", "Carlos Pérez", "carlos@gmail.com", "3107654321")).mostrar_informacion())
    ejecutar(3, "Cliente con correo inválido", lambda: sistema.registrar_cliente(
        Cliente("C003", "Ana Torres", "correo-no-valido", "3005556677")))
    ejecutar(4, "Cliente con parámetro faltante (nombre None)", lambda: sistema.registrar_cliente(
        Cliente("C004", None, "ana@gmail.com", "3005556677")))

    # --- Servicios ---
    ejecutar(5, "Registrar servicio de sala", lambda: sistema.registrar_servicio(
        ReservaSala("S001", "Sala de reuniones", 50000, 12)).describir())
    ejecutar(6, "Registrar alquiler de equipos", lambda: sistema.registrar_servicio(
        AlquilerEquipo("S002", "Computador portátil", 35000, 5)).describir())
    ejecutar(7, "Registrar asesoría especializada", lambda: sistema.registrar_servicio(
        AsesoriaEspecializada("S003", "Asesoría tecnológica", 80000, "programación")).describir())
    ejecutar(8, "Servicio con tarifa negativa", lambda: sistema.registrar_servicio(
        ReservaSala("S004", "Sala inválida", -1000, 10)))

    # --- Reservas ---
    ejecutar(9, "Crear reserva de sala R001",
             lambda: sistema.crear_reserva("R001", "C001", "S001", 2).mostrar_informacion())
    ejecutar(10, "Confirmar reserva R001", lambda: sistema.buscar_reserva("R001").confirmar())
    ejecutar(11, "Procesar reserva R001",
             lambda: f"Costo total: ${sistema.buscar_reserva('R001').procesar():,.2f}")
    ejecutar(12, "Cancelar una reserva ya procesada",
             lambda: sistema.buscar_reserva("R001").cancelar())
    ejecutar(13, "Reserva con cliente inexistente",
             lambda: sistema.crear_reserva("R002", "C999", "S001", 1))
    ejecutar(14, "Reserva con duración inválida (0 horas)",
             lambda: sistema.crear_reserva("R003", "C002", "S001", 0))

    def reserva_equipo():
        reserva = sistema.crear_reserva("R004", "C002", "S002", 3, 2)
        reserva.confirmar()
        costo = reserva.procesar(descuento=0.10)
        return f"{reserva.mostrar_informacion()} | Total: ${costo:,.2f}"
    ejecutar(15, "Crear y procesar alquiler de dos computadores", reserva_equipo)

    def cancelar_pendiente():
        return sistema.crear_reserva("R005", "C001", "S003", 1).cancelar()
    ejecutar(16, "Crear y cancelar una reserva pendiente", cancelar_pendiente)

    def procesar_sin_confirmar():
        return sistema.crear_reserva("R006", "C001", "S003", 1).procesar()
    ejecutar(17, "Procesar una reserva sin confirmar", procesar_sin_confirmar)

    def descuento_invalido():
        reserva = sistema.crear_reserva("R007", "C001", "S003", 2)
        reserva.confirmar()
        return reserva.procesar(descuento=1.5)  # cálculo inconsistente
    ejecutar(18, "Procesar con descuento inconsistente (150%)", descuento_invalido)

    print("\n" + "=" * 72)
    print("RESUMEN FINAL DE RESERVAS")
    print("=" * 72)
    for detalle in sistema.listar_reservas():
        print(detalle)
    print("\nTotal de clientes registrados:", len(sistema.clientes))
    print("Total de servicios registrados:", len(sistema.servicios))
    print("Total de reservas creadas:", len(sistema.reservas))
    imprimir_resumen(resumen)
    print("\nLos eventos y errores quedaron registrados en: software_fj.log")
    print("El sistema finalizó la demostración sin detenerse por los errores.")


def ejecutar_pruebas_validacion():
    """24 pruebas de las validaciones reforzadas. Resultado esperado:
    2 exitosas (V20 y V24), 22 rechazos controlados y 0 errores inesperados."""
    resumen = {"exitosas": 0, "controlados": 0, "inesperados": 0}
    print("=" * 72)
    print(" PRUEBAS DE VALIDACIÓN REFORZADA")
    print("=" * 72)

    def ejecutar(numero, descripcion, accion):
        ejecutar_operacion(resumen, f"V{numero}", descripcion, accion)

    def sistema_base(unidades=5):
        sistema = SistemaSoftwareFJ()
        sistema.registrar_cliente(Cliente("C001", "Laura Gómez", "laura@gmail.com", "3001234567"))
        sistema.registrar_servicio(ReservaSala("S001", "Sala de reuniones", 50000, 12))
        sistema.registrar_servicio(AlquilerEquipo("S002", "Computador portátil", 35000, unidades))
        return sistema

    def reserva_confirmada(sistema, codigo="R001", servicio="S001", duracion=2, cantidad=1):
        reserva = sistema.crear_reserva(codigo, "C001", servicio, duracion, cantidad)
        reserva.confirmar()
        return reserva

    def con_estado(reserva, accion):
        """Ejecuta la acción y muestra que el estado/costo no cambian si falla."""
        try:
            return accion()
        finally:
            print(f"   (Estado tras el intento: {reserva.estado}, costo: {reserva.costo})")

    # --- Números inválidos al crear objetos y reservas ---
    ejecutar(1, "Tarifa NaN", lambda: ReservaSala("S9", "Sala", float("nan"), 5))
    ejecutar(2, "Tarifa infinita", lambda: ReservaSala("S9", "Sala", math.inf, 5))
    ejecutar(3, "Tarifa booleana (True)", lambda: ReservaSala("S9", "Sala", True, 5))
    ejecutar(4, "Capacidad booleana (True)", lambda: ReservaSala("S9", "Sala", 1000, True))
    ejecutar(5, "Duración NaN al crear reserva",
             lambda: sistema_base().crear_reserva("R1", "C001", "S001", float("nan")))
    ejecutar(6, "Duración infinita al crear reserva",
             lambda: sistema_base().crear_reserva("R1", "C001", "S001", math.inf))
    ejecutar(7, "Cantidad booleana en alquiler de equipo",
             lambda: sistema_base().crear_reserva("R1", "C001", "S002", 2, True))

    # --- Impuesto y descuento al procesar ---
    def procesar_con(**kwargs):
        reserva = reserva_confirmada(sistema_base())
        return con_estado(reserva, lambda: reserva.procesar(**kwargs))
    ejecutar(8, "Procesar con impuesto NaN", lambda: procesar_con(impuesto=float("nan")))
    ejecutar(9, "Procesar con impuesto negativo", lambda: procesar_con(impuesto=-0.5))
    ejecutar(10, "Procesar con impuesto mayor que 100 %", lambda: procesar_con(impuesto=1.5))
    ejecutar(11, "Procesar con impuesto booleano", lambda: procesar_con(impuesto=True))
    ejecutar(12, "Procesar con impuesto en texto", lambda: procesar_con(impuesto="0.19"))
    ejecutar(13, "Procesar con descuento negativo", lambda: procesar_con(descuento=-0.2))
    ejecutar(14, "Procesar con descuento del 100 % (costo cero)", lambda: procesar_con(descuento=1))
    ejecutar(15, "Procesar con descuento infinito", lambda: procesar_con(descuento=math.inf))

    def costo_directo():
        reserva = reserva_confirmada(sistema_base())
        reserva.costo = -500
    ejecutar(16, "Asignar costo negativo directamente", costo_directo)

    # --- Disponibilidad revisada de nuevo ---
    def deshabilitado_antes_de_confirmar():
        sistema = sistema_base()
        reserva = sistema.crear_reserva("R1", "C001", "S001", 2)
        sistema.servicios[0].cambiar_disponibilidad(False)
        return con_estado(reserva, reserva.confirmar)
    ejecutar(17, "Confirmar con el servicio deshabilitado después de crear la reserva",
             deshabilitado_antes_de_confirmar)

    def deshabilitado_antes_de_procesar():
        sistema = sistema_base()
        reserva = reserva_confirmada(sistema)
        sistema.servicios[0].cambiar_disponibilidad(False)
        return con_estado(reserva, reserva.procesar)
    ejecutar(18, "Procesar con el servicio deshabilitado después de confirmar",
             deshabilitado_antes_de_procesar)

    def inventario_consumido():
        sistema = sistema_base(unidades=3)
        primera = reserva_confirmada(sistema, "R1", "S002", 2, 2)
        segunda = reserva_confirmada(sistema, "R2", "S002", 2, 2)
        primera.procesar()
        return con_estado(segunda, segunda.procesar)
    ejecutar(19, "Procesar equipo cuyo inventario consumió otra reserva", inventario_consumido)

    def reactivar_y_procesar():
        sistema = sistema_base()
        reserva = reserva_confirmada(sistema)
        sistema.servicios[0].cambiar_disponibilidad(False)
        sistema.servicios[0].cambiar_disponibilidad(True)
        return f"Costo total: ${reserva.procesar(impuesto=0.19, descuento=0.10):,.2f}"
    ejecutar(20, "Reactivar el servicio y procesar correctamente (caso válido)", reactivar_y_procesar)

    # --- Teléfono ---
    ejecutar(21, "Teléfono con letras (antes se eliminaban)",
             lambda: Cliente("C9", "Ana Torres", "ana@gmail.com", "300ABC4567"))
    ejecutar(22, "Teléfono con letras entre los números",
             lambda: Cliente("C9", "Ana Torres", "ana@gmail.com", "3001a234567"))
    ejecutar(23, "Teléfono numérico (no texto)",
             lambda: Cliente("C9", "Ana Torres", "ana@gmail.com", 3001234567))
    ejecutar(24, "Teléfono con formato válido (+57 300 123-4567)",
             lambda: Cliente("C9", "Ana Torres", "ana@gmail.com",
                             "+57 300 123-4567").mostrar_informacion())

    print("\n" + "=" * 72)
    imprimir_resumen(resumen)
    print("Resultado esperado: 2 exitosas (V20 y V24), 22 rechazos controlados y 0 inesperados.")
