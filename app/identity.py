"""DNI canónico para altas, modificaciones y migración de datos existentes."""
import re


def normalize_dni(value):
    if not isinstance(value, str):
        raise ValueError('El DNI es obligatorio y debe ingresarse como texto')
    value = re.sub(r'[.\s]', '', value)
    if not re.fullmatch(r'[0-9]{7,8}', value) or int(value) == 0:
        raise ValueError('Ingresá un DNI de 7 u 8 dígitos, sin CUIL/CUIT')
    return value

