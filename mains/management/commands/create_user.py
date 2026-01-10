# mains/management/commands/create_user.py
from django.core.management.base import BaseCommand
from mains.models import Staff, Admin, Complainer
from django.contrib.auth.hashers import make_password

class Command(BaseCommand):
    help = 'Create a CIMS user (staff, admin, or complainer)'

    def add_arguments(self, parser):
        parser.add_argument('role', type=str, help='Role: staff, admin, or complainer')
        parser.add_argument('id_or_email', type=str, help='Email for staff/admin, ID for complainer')
        parser.add_argument('name', type=str, help='Full Name')
        parser.add_argument('password', type=str, help='Password')

    def handle(self, *args, **options):
        role = options['role'].lower()
        id_email = options['id_or_email']
        name = options['name']
        hashed_pwd = make_password(options['password'])

        try:
            if role == 'staff':
                Staff.objects.create(staffemail=id_email, staffname=name, staffpassword=hashed_pwd)
            elif role == 'admin':
                Admin.objects.create(adminNRIC=id_email, adminname=name, adminemail=id_email, adminpassword=hashed_pwd)
            elif role == 'complainer':
                Complainer.objects.create(complainerid=id_email, complainername=name, complainerpassword=hashed_pwd)
            else:
                self.stdout.write(self.style.ERROR(f'Invalid role: {role}'))
                return

            self.stdout.write(self.style.SUCCESS(f'Successfully created {role}: {name}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))