from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('authen', '0003_alter_customuser_gender'),
    ]

    operations = [
        migrations.AlterField(
            model_name='proimage',
            name='user',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='proimagemodel', to=settings.AUTH_USER_MODEL),
        ),
    ]
