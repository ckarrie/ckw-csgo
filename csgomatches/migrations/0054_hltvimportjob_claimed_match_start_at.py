from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('csgomatches', '0053_hltvimportjob_is_opponent_check'),
    ]

    operations = [
        migrations.AddField(
            model_name='hltvimportjob',
            name='claimed_match_start_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
