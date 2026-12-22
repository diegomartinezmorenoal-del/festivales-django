from django.core.exceptions import ValidationError


def validar_tamano_5mb(archivo):
    # Validador para campos de imagen y archivo: el archivo no puede pesar
    # más de 5 MB (5 * 1024 * 1024 bytes).
    limite = 5 * 1024 * 1024
    if archivo.size > limite:
        raise ValidationError('El archivo no puede pesar más de 5 MB.')