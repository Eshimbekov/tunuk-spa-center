from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0002_content_models"),
    ]

    operations = [
        migrations.CreateModel(
            name="AboutCenterContent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("history_title", models.CharField(default="История центра", max_length=255, verbose_name="Заголовок истории")),
                ("history_text", models.TextField(verbose_name="Текст истории")),
                ("mission_title", models.CharField(default="Наша миссия", max_length=255, verbose_name="Заголовок миссии")),
                ("mission_text", models.TextField(verbose_name="Текст миссии")),
                ("advantages_title", models.CharField(default="Преимущества", max_length=255, verbose_name="Заголовок преимуществ")),
                ("advantage_one_title", models.CharField(default="Современное оборудование", max_length=255, verbose_name="Преимущество 1 — заголовок")),
                ("advantage_one_text", models.TextField(verbose_name="Преимущество 1 — текст")),
                ("advantage_two_title", models.CharField(default="Профессиональные специалисты", max_length=255, verbose_name="Преимущество 2 — заголовок")),
                ("advantage_two_text", models.TextField(verbose_name="Преимущество 2 — текст")),
                ("advantage_three_title", models.CharField(default="Комфортная SPA-зона", max_length=255, verbose_name="Преимущество 3 — заголовок")),
                ("advantage_three_text", models.TextField(verbose_name="Преимущество 3 — текст")),
                ("advantage_four_title", models.CharField(default="Удобное расположение", max_length=255, verbose_name="Преимущество 4 — заголовок")),
                ("advantage_four_text", models.TextField(verbose_name="Преимущество 4 — текст")),
            ],
            options={"verbose_name": "О центре", "verbose_name_plural": "О центре"},
        ),
    ]
