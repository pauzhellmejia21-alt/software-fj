"""Clase Reserva: integra cliente, servicio, duración y estado."""

from .entidades import Cliente, Entidad
from .excepciones import (CalculoInconsistenteError, DatosInvalidosError,
                          OperacionNoPermitidaError, ReservaInvalidaError,
                          ServicioNoDisponibleError)
from .registro import logger
from .servicios import Servicio
from .validaciones import validar_costo, validar_entero


class Reserva(Entidad):
    """Reserva de un servicio por parte de un cliente."""

    ESTADOS = ("Pendiente", "Confirmada", "Cancelada", "Procesada")

    def __init__(self, identificador, cliente, servicio, duracion, cantidad=1):
        super().__init__(identificador)
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("La reserva debe estar asociada a un cliente válido.")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("La reserva debe estar asociada a un servicio válido.")
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.cantidad = validar_entero(cantidad, "La cantidad", 1)
        self._estado = "Pendiente"
        self._costo = 0.0
        # Disponibilidad y parámetros se comprueban al crear la reserva...
        self._verificar_disponibilidad()
        logger.info("Reserva %s creada para el cliente %s.", self.identificador, cliente.nombre)

    # ---- Atributos protegidos: no admiten valores inválidos -------------
    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in self.ESTADOS:
            raise DatosInvalidosError(
                f"Estado no válido. Estados permitidos: {', '.join(self.ESTADOS)}.")
        self._estado = valor

    @property
    def costo(self):
        return self._costo

    @costo.setter
    def costo(self, valor):
        self._costo = validar_costo(valor)  # positivo y finito

    def _verificar_disponibilidad(self):
        """Se ejecuta al crear, confirmar y procesar: entre un paso y otro el
        servicio pudo deshabilitarse o quedarse sin unidades."""
        if not self.servicio.disponible:
            raise ServicioNoDisponibleError("El servicio no está disponible actualmente.")
        # Polimorfismo: cada servicio valida a su manera, sin if por tipo.
        self.servicio.validar_parametros(self.duracion, self.cantidad)

    def confirmar(self):
        """Pendiente -> Confirmada."""
        if self.estado != "Pendiente":
            raise OperacionNoPermitidaError("Solo se pueden confirmar reservas pendientes.")
        self._verificar_disponibilidad()  # si falla, el estado no cambia
        self.estado = "Confirmada"
        logger.info("Reserva %s confirmada.", self.identificador)
        return "Reserva confirmada correctamente."

    def cancelar(self):
        """Cancela una reserva que no esté cancelada ni procesada."""
        if self.estado in ("Cancelada", "Procesada"):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar una reserva en estado {self.estado}.")
        self.estado = "Cancelada"
        logger.info("Reserva %s cancelada.", self.identificador)
        return "Reserva cancelada correctamente."

    def procesar(self, impuesto=0.19, descuento=0):
        """Confirmada -> Procesada, calculando el costo final."""
        if self.estado != "Confirmada":
            raise OperacionNoPermitidaError("La reserva debe estar confirmada antes de procesarse.")
        try:
            # 1. Se vuelve a verificar la disponibilidad (pudo cambiar tras confirmar).
            self._verificar_disponibilidad()
            # 2. Se calcula y valida el costo SIN modificar todavía la reserva.
            costo = self.servicio.calcular_costo_total(
                self.duracion, self.cantidad, impuesto, descuento)
        except (DatosInvalidosError, ServicioNoDisponibleError,
                CalculoInconsistenteError) as error:
            logger.exception("Error al procesar la reserva %s.", self.identificador)
            # Encadenamiento: el error original queda como causa.
            raise ReservaInvalidaError(f"No fue posible procesar la reserva: {error}") from error
        else:
            # 3. Solo con todo validado se consumen recursos, se guarda el costo y cambia el estado.
            self.servicio.consumir_recursos(self.cantidad)
            self.costo = costo
            self.estado = "Procesada"
            logger.info("Reserva %s procesada. Costo: %.2f", self.identificador, costo)
            return costo
        finally:
            logger.info("Finalizó el intento de procesamiento de la reserva %s.", self.identificador)

    def mostrar_informacion(self):
        return (f"Reserva {self.identificador} | Cliente: {self.cliente.nombre} | "
                f"Servicio: {self.servicio.nombre} | Duración: {self.duracion} | "
                f"Estado: {self.estado} | Costo: ${self.costo:,.2f}")
