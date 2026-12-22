from django.core.mail.backends.console import EmailBackend as ConsolaBackend


class EmailBackend(ConsolaBackend):
    # El backend de consola de Django escribe el correo codificado
    # (quoted-printable) y parte los enlaces largos en dos lineas, lo que los
    # rompe al copiarlos. Este imprime el correo tal cual, en texto normal.
    def write_message(self, message):
        self.stream.write('\n' + '=' * 60 + '\n')
        self.stream.write(f'CORREO PARA: {", ".join(message.to)}\n')
        self.stream.write(f'ASUNTO: {message.subject}\n\n')
        self.stream.write(message.body + '\n')
        self.stream.write('=' * 60 + '\n')
