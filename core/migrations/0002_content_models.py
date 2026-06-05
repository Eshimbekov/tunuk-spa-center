from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="client",
            name="phone",
            field=models.CharField(max_length=20, unique=True, verbose_name="Телефон"),
        ),
        migrations.CreateModel(
            name="ContactInfo",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("phone", models.CharField(blank=True, max_length=30, verbose_name="Телефон")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
                ("address", models.CharField(blank=True, max_length=255, verbose_name="Адрес")),
                ("working_hours", models.CharField(blank=True, max_length=120, verbose_name="График работы")),
                ("map_link", models.URLField(blank=True, verbose_name="Ссылка на карту")),
                ("map_embed", models.TextField(blank=True, verbose_name="Код карты iframe или embed-ссылка")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Обновлено")),
            ],
            options={"verbose_name": "Контакты", "verbose_name_plural": "Контакты"},
        ),
        migrations.CreateModel(
            name="FAQ",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question", models.CharField(max_length=255, verbose_name="Вопрос")),
                ("answer", models.TextField(verbose_name="Ответ")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Порядок")),
                ("is_active", models.BooleanField(default=True, verbose_name="Показывать")),
            ],
            options={"verbose_name": "FAQ", "verbose_name_plural": "FAQ", "ordering": ["order", "id"]},
        ),
        migrations.CreateModel(
            name="GalleryImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(blank=True, max_length=100, verbose_name="Название")),
                ("image", models.ImageField(upload_to="gallery/", verbose_name="Фото")),
                ("alt_text", models.CharField(blank=True, max_length=150, verbose_name="Alt текст")),
                ("page", models.CharField(choices=[("all", "Все страницы"), ("index", "Главная"), ("about", "О центре"), ("services", "Услуги")], default="all", max_length=20, verbose_name="Страница")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Порядок")),
                ("is_active", models.BooleanField(default=True, verbose_name="Показывать")),
            ],
            options={"verbose_name": "Фото галереи", "verbose_name_plural": "Галерея", "ordering": ["order", "id"]},
        ),
        migrations.CreateModel(
            name="PageText",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("page", models.CharField(choices=[("index", "Главная"), ("about", "О центре"), ("services", "Услуги"), ("pricing", "Абонементы"), ("booking", "Запись")], max_length=20, verbose_name="Страница")),
                ("section", models.CharField(max_length=50, verbose_name="Ключ секции")),
                ("title", models.CharField(blank=True, max_length=255, verbose_name="Заголовок")),
                ("subtitle", models.TextField(blank=True, verbose_name="Подзаголовок")),
                ("body", models.TextField(blank=True, verbose_name="Текст")),
                ("is_active", models.BooleanField(default=True, verbose_name="Показывать")),
            ],
            options={"verbose_name": "Текст страницы", "verbose_name_plural": "Тексты страниц", "ordering": ["page", "section"], "unique_together": {("page", "section")}},
        ),
    ]
