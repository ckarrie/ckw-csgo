from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('csgomatches', '0052_hltv_import_jobs'),
    ]

    operations = [
        migrations.AddField(
            model_name='hltvimportjob',
            name='is_opponent_check',
            field=models.BooleanField(default=False),
        ),
    ]
