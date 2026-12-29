import enum


class UserRole(str, enum.Enum):
    admin_alcaldia = "admin_alcaldia"
    operador_veterinario = "operador_veterinario"
    brigadista_rescatista = "brigadista_rescatista"
    ciudadano_adoptante = "ciudadano_adoptante"


class Species(str, enum.Enum):
    canino = "canino"
    felino = "felino"


class Sex(str, enum.Enum):
    macho = "macho"
    hembra = "hembra"
    desconocido = "desconocido"


class AnimalSituation(str, enum.Enum):
    en_calle = "en_calle"
    en_hogar_paso = "en_hogar_paso"
    en_centro_bienestar = "en_centro_bienestar"
    en_proceso_adopcion = "en_proceso_adopcion"
    adoptado = "adoptado"
    fallecido = "fallecido"


class VulnerabilityLevel(str, enum.Enum):
    baja = "baja"
    media = "media"
    alta = "alta"
    critica = "critica"


class Temperament(str, enum.Enum):
    docil = "docil"
    timido = "timido"
    agresivo = "agresivo"
    desconocido = "desconocido"


class HealthStatus(str, enum.Enum):
    sano = "sano"
    enfermo = "enfermo"
    en_tratamiento = "en_tratamiento"
    critico = "critico"
    desconocido = "desconocido"


class SterilizationStatus(str, enum.Enum):
    entero = "entero"
    esterilizado = "esterilizado"
    programado = "programado"


class AdoptionStatus(str, enum.Enum):
    pendiente = "pendiente"
    en_estudio = "en_estudio"
    aprobada = "aprobada"
    rechazada = "rechazada"


class DewormingKind(str, enum.Enum):
    interna = "interna"
    externa = "externa"
