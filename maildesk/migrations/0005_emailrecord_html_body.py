from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('maildesk', '0004_emailrecord_received_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='emailrecord',
            name='html_body',
            field=models.TextField(blank=True, default=''),
        ),
        migrations.AlterModelOptions(
            name='emailrecord',
            options={'ordering': ['-received_at', '-processed_at']},
        ),
    ]
