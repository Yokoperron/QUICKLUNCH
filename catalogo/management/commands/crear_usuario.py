from django.core.management.base import BaseCommand, CommandError
from catalogo.models import Usuario


class Command(BaseCommand):
    help = "Registra un usuario en la aplicación."

    def add_arguments(self, parser):
        parser.add_argument("nombre", type=str)
        parser.add_argument("password", type=str)
        parser.add_argument("rol", type=str)

    def handle(self, *args, **options):
        nombre = options['nombre']
        password = options['password']
        rol = options['rol']

        roles_definidos = [r[0] for r in Usuario.Roles.choices]

        if rol not in roles_definidos:
            raise CommandError(f'Rol invalido. Rol debe ser uno de {roles_definidos}')

        usuario = Usuario(username = nombre, rol = rol)
        usuario.set_password(password)
        usuario.save()

        self.stdout.write('Usuario creado con éxito.')
