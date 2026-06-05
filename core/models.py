from django.db import models


SERVICE_FALLBACK_IMAGES = {
    "тренаж": "/static/img/7890Qc.jpg",
    "spa": "/static/img/2dfcbeac-25cf-40b7-b6fe-63e581a286b9.jpg",
    "массаж": "/static/img/WhatsApp Image 2026-03-03 at 20.06.58.jpeg",
    "басс": "/static/img/ChatGPT Image 11 #U0444#U0435#U0432#U0440. 2026 #U0433., 21_54_05.png",
    "групп": "/static/img/7890Qc.jpg",
    "персон": "/static/img/2dfcbeac-25cf-40b7-b6fe-63e581a286b9.jpg",
}

class Review(models.Model):
    name = models.CharField("Имя", max_length=100)
    text = models.TextField("Текст отзыва")
    rating = models.PositiveSmallIntegerField("Оценка", default=5)
    city = models.CharField("Город", max_length=100, blank=True)
    is_active = models.BooleanField("Показывать", default=True)
    order = models.PositiveIntegerField("Порядок", default=0)
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.name} ({self.rating}/5)"
    


class Specialist(models.Model):
    full_name = models.CharField("Имя", max_length=120)
    position = models.CharField("Должность", max_length=120)
    description = models.TextField("Описание", blank=True)

    photo = models.ImageField("Фото", upload_to="specialists/")

    experience = models.PositiveIntegerField("Опыт (лет)", default=0)

    is_active = models.BooleanField("Показывать", default=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Специалист"
        verbose_name_plural = "Специалисты"
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.full_name


class Service(models.Model):
    title = models.CharField("Название услуги", max_length=100)
    description = models.TextField("Описание")
    image = models.ImageField("Изображение", upload_to="services/", blank=True, null=True)
    is_active = models.BooleanField("Активна", default=True)

    def __str__(self):
        return self.title

    @property
    def display_image_url(self):
        if self.image:
            return self.image.url
        title = self.title.lower()
        for key, value in SERVICE_FALLBACK_IMAGES.items():
            if key in title:
                return value
        return "/static/img/7890Qc.jpg"

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"


class Specialist(models.Model):
    full_name = models.CharField("ФИО", max_length=150)
    position = models.CharField("Должность", max_length=100)
    photo = models.ImageField("Фото", upload_to="specialists/", blank=True, null=True)
    specialization = models.CharField("Специализация", max_length=150)
    work_schedule = models.CharField("График работы", max_length=150, blank=True)
    is_active = models.BooleanField("Активен", default=True)

    def __str__(self):
        return f"{self.full_name} — {self.position}"

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"


class Membership(models.Model):
    name = models.CharField("Название абонемента", max_length=100)
    description = models.TextField("Описание")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    duration_days = models.PositiveIntegerField("Срок действия (дней)")
    included_services = models.ManyToManyField(Service, verbose_name="Включённые услуги", blank=True)
    restrictions = models.TextField("Ограничения", blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Абонемент"
        verbose_name_plural = "Абонементы"


class Client(models.Model):
    STATUS_CHOICES = [
        ("active", "Активен"),
        ("frozen", "Заморожен"),
        ("expired", "Просрочен"),
    ]

    full_name = models.CharField("ФИО", max_length=150)
    photo = models.ImageField("Фото", upload_to="clients/", blank=True, null=True)
    phone = models.CharField("Телефон", max_length=20, unique=True)
    email = models.EmailField("Email", blank=True)
    birth_date = models.DateField("Дата рождения", blank=True, null=True)
    membership = models.ForeignKey(
        Membership,
        verbose_name="Абонемент",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    membership_end_date = models.DateField("Срок действия абонемента", blank=True, null=True)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default="active")

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "Ожидает"),
        ("confirmed", "Подтверждено"),
        ("cancelled", "Отменено"),
    ]

    client = models.ForeignKey(
        Client,
        verbose_name="Клиент",
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    service = models.ForeignKey(
        Service,
        verbose_name="Услуга",
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    date = models.DateField("Дата")
    time = models.TimeField("Время")
    specialist = models.ForeignKey(
        Specialist,
        verbose_name="Специалист",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="bookings",
    )
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    def __str__(self):
        return f"{self.client.full_name} - {self.service.title} - {self.date} {self.time}"

    class Meta:
        verbose_name = "Запись"
        verbose_name_plural = "Записи"
        ordering = ["-date", "-time"]


class FAQ(models.Model):
    question = models.CharField("Вопрос", max_length=255)
    answer = models.TextField("Ответ")
    order = models.PositiveIntegerField("Порядок", default=0)
    is_active = models.BooleanField("Показывать", default=True)

    def __str__(self):
        return self.question

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "FAQ"
        ordering = ["order", "id"]


class ContactInfo(models.Model):
    phone = models.CharField("Телефон", max_length=30, blank=True)
    email = models.EmailField("Email", blank=True)
    address = models.CharField("Адрес", max_length=255, blank=True)
    working_hours = models.CharField("График работы", max_length=120, blank=True)
    map_link = models.URLField("Ссылка на карту", blank=True)
    map_embed = models.TextField("Код карты iframe или embed-ссылка", blank=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    def __str__(self):
        return self.address or "Контакты"

    class Meta:
        verbose_name = "Контакты"
        verbose_name_plural = "Контакты"


class GalleryImage(models.Model):
    PAGE_CHOICES = [
        ("all", "Все страницы"),
        ("index", "Главная"),
        ("about", "О центре"),
        ("services", "Услуги"),
    ]

    title = models.CharField("Название", max_length=100, blank=True)
    image = models.ImageField("Фото", upload_to="gallery/")
    alt_text = models.CharField("Alt текст", max_length=150, blank=True)
    page = models.CharField("Страница", max_length=20, choices=PAGE_CHOICES, default="all")
    order = models.PositiveIntegerField("Порядок", default=0)
    is_active = models.BooleanField("Показывать", default=True)

    def __str__(self):
        return self.title or f"Фото {self.pk}"

    class Meta:
        verbose_name = "Фото галереи"
        verbose_name_plural = "Галерея"
        ordering = ["order", "id"]


class PageText(models.Model):
    PAGE_CHOICES = [
        ("index", "Главная"),
        ("about", "О центре"),
        ("services", "Услуги"),
        ("pricing", "Абонементы"),
        ("booking", "Запись"),
    ]

    page = models.CharField("Страница", max_length=20, choices=PAGE_CHOICES)
    section = models.CharField("Ключ секции", max_length=50)
    title = models.CharField("Заголовок", max_length=255, blank=True)
    subtitle = models.TextField("Подзаголовок", blank=True)
    body = models.TextField("Текст", blank=True)
    is_active = models.BooleanField("Показывать", default=True)

    def __str__(self):
        return f"{self.get_page_display()} — {self.section}"

    class Meta:
        verbose_name = "Текст страницы"
        verbose_name_plural = "Тексты страниц"
        unique_together = ("page", "section")
        ordering = ["page", "section"]


class AboutCenterContent(models.Model):
    history_title = models.CharField("Заголовок истории", max_length=255, default="История центра")
    history_text = models.TextField("Текст истории")
    mission_title = models.CharField("Заголовок миссии", max_length=255, default="Наша миссия")
    mission_text = models.TextField("Текст миссии")
    advantages_title = models.CharField("Заголовок преимуществ", max_length=255, default="Преимущества")
    advantage_one_title = models.CharField("Преимущество 1 — заголовок", max_length=255, default="Современное оборудование")
    advantage_one_text = models.TextField("Преимущество 1 — текст")
    advantage_two_title = models.CharField("Преимущество 2 — заголовок", max_length=255, default="Профессиональные специалисты")
    advantage_two_text = models.TextField("Преимущество 2 — текст")
    advantage_three_title = models.CharField("Преимущество 3 — заголовок", max_length=255, default="Комфортная SPA-зона")
    advantage_three_text = models.TextField("Преимущество 3 — текст")
    advantage_four_title = models.CharField("Преимущество 4 — заголовок", max_length=255, default="Удобное расположение")
    advantage_four_text = models.TextField("Преимущество 4 — текст")

    def __str__(self):
        return "Контент страницы «О центре»"

    class Meta:
        verbose_name = "О центре"
        verbose_name_plural = "О центре"
