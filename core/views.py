from urllib.parse import quote

from django.db import OperationalError, ProgrammingError
from django.db.models import Q
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingForm, ClientForm, ReviewForm
from .models import (
    AboutCenterContent,
    ContactInfo,
    FAQ,
    GalleryImage,
    Membership,
    Client,
    PageText,
    Review,
    Service,
    Specialist,
)
FALLBACK_SPECIALISTS = [
    {
        "full_name": "Айбек",
        "position": "Фитнес тренер",
        "description": "Персональные тренировки и программы восстановления.",
        "experience": 5,
        "display_photo_url": "/static/img/team1.jpg",
    },
    {
        "full_name": "Алина",
        "position": "Массажист",
        "description": "Классический и расслабляющий массаж.",
        "experience": 4,
        "display_photo_url": "/static/img/team2.jpg",
    },
]

FALLBACK_REVIEWS = [
    {
        "name": "Айбек",
        "text": "Отличный SPA центр. Очень понравился массаж и атмосфера.",
        "rating": 5,
        "city": "Джалал-Абад",
    },
    {
        "name": "Нурлан",
        "text": "Хожу в тренажёрный зал уже 3 месяца. Всё чисто и современно.",
        "rating": 5,
        "city": "Джалал-Абад",
    },
    {
        "name": "Алина",
        "text": "Лучший массаж в городе. Рекомендую!",
        "rating": 5,
        "city": "Джалал-Абад",
    },
]


FALLBACK_CONTACT = {
    "phone": "+996 XXX XXX XXX",
    "email": "info@tunukspa.kg",
    "address": "Джалал-Абад, ул. Осмонова, 74",
    "working_hours": "Ежедневно, 08:00 – 22:00",
    "map_link": "https://www.google.com/maps?q=Tunuk+Spa+Relax+%26+Sport+Jalal-Abad",
    "map_embed": "https://www.google.com/maps?q=Tunuk+Spa+Relax+%26+Sport+Jalal-Abad&output=embed",
}

FALLBACK_FAQS = [
    {
        "question": "Нужна ли предварительная запись?",
        "answer": "Да, запись помогает выбрать удобное время и специалиста. При наличии свободных мест можно прийти и без записи.",
    },
    {
        "question": "Можно ли выбрать специалиста?",
        "answer": "Да, при онлайн-записи можно выбрать подходящего тренера или массажиста.",
    },
    {
        "question": "Есть ли абонементы только для SPA?",
        "answer": "Да, администратор может предложить отдельные SPA-пакеты и комбинированные варианты.",
    },
]

FALLBACK_SERVICES = [
    {
        "title": "Тренажёрный зал",
        "description": "Профессиональное оборудование, кардио-зона, свободные веса и комфортные условия для прогресса.",
        "display_image_url": "/static/img/7890Qc.jpg",
    },
    {
        "title": "SPA-зона",
        "description": "Сауна, хаммам и зона релаксации для восстановления после активного дня.",
        "display_image_url": "/static/img/2dfcbeac-25cf-40b7-b6fe-63e581a286b9.jpg",
    },
    {
        "title": "Массаж",
        "description": "Классический, спортивный, расслабляющий и лечебный массаж под ваши задачи.",
        "display_image_url": "/static/img/WhatsApp Image 2026-03-03 at 20.06.58.jpeg",
    },
    {
        "title": "Бассейн",
        "description": "Свободное плавание, аквааэробика и комфортная зона отдыха.",
        "display_image_url": "/static/img/ChatGPT Image 11 #U0444#U0435#U0432#U0440. 2026 #U0433., 21_54_05.png",
    },
    {
        "title": "Групповые занятия",
        "description": "Энергичные тренировки в группе для мотивации и результата.",
        "display_image_url": "/static/img/7890Qc.jpg",
    },
    {
        "title": "Персональные тренировки",
        "description": "Индивидуальный план, контроль техники и быстрое достижение цели.",
        "display_image_url": "/static/img/2dfcbeac-25cf-40b7-b6fe-63e581a286b9.jpg",
    },
]

FALLBACK_MEMBERSHIPS = [
    {
        "name": "Базовый",
        "description": "Тренажёрный зал, кардио и свободные веса.",
        "price": "от 0",
        "duration_days": 30,
        "restrictions": "Цена уточняется у администратора.",
        "services_text": ["Тренажёрный зал", "Кардио и свободные веса", "Консультация по плану"],
    },
    {
        "name": "Премиум",
        "description": "Зал + SPA-восстановление.",
        "price": "от 0",
        "duration_days": 30,
        "restrictions": "Условия уточняются.",
        "services_text": ["Тренажёрный зал", "SPA-зона", "Приоритетное время записи"],
    },
    {
        "name": "VIP",
        "description": "Максимум комфорта и гибкости.",
        "price": "от 0",
        "duration_days": 30,
        "restrictions": "Цена уточняется.",
        "services_text": ["Зал + SPA-зона", "Персональная поддержка", "Гибкие условия посещения"],
    },
    {
        "name": "SPA-only",
        "description": "Только восстановление.",
        "price": "от 0",
        "duration_days": 30,
        "restrictions": "Условия уточняются.",
        "services_text": ["Сауна / хаммам", "Зона релаксации", "Удобные интервалы"],
    },
    {
        "name": "Массажные пакеты",
        "description": "Курс процедур с выгодой.",
        "price": "от 0",
        "duration_days": 30,
        "restrictions": "Доступные варианты уточняются.",
        "services_text": ["Классический массаж", "Спортивный массаж", "Скидка на курс"],
    },
]

FALLBACK_PAGE_TEXTS = {
    "index": {
        "hero": {
            "title": "Здоровье, сила и восстановление — в одном месте",
            "subtitle": "Тренажёрный зал, SPA, массаж и зоны восстановления. Уютная атмосфера, технологии и забота о каждом.",
        }
    },
    "about": {
        "hero": {
            "title": "О центре",
            "subtitle": "Мы объединяем комфорт, технологии и атмосферу расслабления — чтобы вы чувствовали себя спокойно и уверенно.",
        }
    },
    "services": {
        "hero": {
            "title": "Услуги",
            "subtitle": "Выберите направление: фитнес, SPA, массаж или бассейн — и запишитесь онлайн за минуту.",
        }
    },
    "pricing": {
        "hero": {
            "title": "Абонементы и цены",
            "subtitle": "Выберите формат, который подходит под ваш график: тренировки, SPA или полный пакет.",
        }
    },
    "booking": {
        "hero": {
            "title": "Онлайн запись",
            "subtitle": "Выберите услугу, дату и время, а мы свяжемся с вами для подтверждения.",
        }
    },
}

FALLBACK_ABOUT_CONTENT = {
    "history_title": "История центра",
    "history_text": "Tunuk Spa Center создан как пространство, где тренировки и восстановление дополняют друг друга. Мы объединили фитнес, SPA и комфортную атмосферу, чтобы человек мог заботиться о себе в одном месте.",
    "mission_title": "Наша миссия",
    "mission_text": "Наша миссия — помогать людям чувствовать баланс, силу и уверенность каждый день через качественный сервис, внимание к деталям и современный подход к здоровью.",
    "advantages_title": "Преимущества",
    "advantage_one_title": "Современное оборудование",
    "advantage_one_text": "Профессиональные тренажёры и SPA-оборудование для безопасности и эффективности.",
    "advantage_two_title": "Профессиональные специалисты",
    "advantage_two_text": "Опытные тренеры и мастера восстановления, внимательные к целям каждого клиента.",
    "advantage_three_title": "Комфортная SPA-зона",
    "advantage_three_text": "Сауна, хаммам и зона релаксации для полноценной перезагрузки.",
    "advantage_four_title": "Удобное расположение",
    "advantage_four_text": "Удобная локация и быстрый доступ для клиентов центра.",
}


def get_contact_info():
    try:
        contact = ContactInfo.objects.first()
    except (OperationalError, ProgrammingError):
        contact = None
    if contact:
        return contact
    return type("ContactFallback", (), FALLBACK_CONTACT)()

def get_reviews(limit=None):
    try:
        reviews = list(Review.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError):
        reviews = []

    if reviews:
        return reviews[:limit] if limit else reviews

    fallback = FALLBACK_REVIEWS[:limit] if limit else FALLBACK_REVIEWS
    return [type("ReviewFallback", (), item)() for item in fallback]


def get_about_content():
    try:
        content = AboutCenterContent.objects.first()
    except (OperationalError, ProgrammingError):
        content = None
    if content:
        return content
    return type("AboutFallback", (), FALLBACK_ABOUT_CONTENT)()


def get_page_texts(page):
    data = {}
    try:
        items = PageText.objects.filter(page=page, is_active=True)
        for item in items:
            data[item.section] = item
    except (OperationalError, ProgrammingError):
        pass

    fallback = FALLBACK_PAGE_TEXTS.get(page, {})
    for section, content in fallback.items():
        data.setdefault(section, type("PageTextFallback", (), content)())
    return data


def get_gallery(page, limit=None):
    try:
        queryset = GalleryImage.objects.filter(is_active=True).filter(
            Q(page=page) | Q(page="all")
        )
        if limit:
            queryset = queryset[:limit]
        return queryset
    except (OperationalError, ProgrammingError):
        return []


def get_faqs(limit=None):
    try:
        faqs = list(FAQ.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError):
        faqs = []
    if faqs:
        return faqs[:limit] if limit else faqs
    fallback = FALLBACK_FAQS[:limit] if limit else FALLBACK_FAQS
    return [type("FAQFallback", (), item)() for item in fallback]



def get_specialists(limit=None):
    try:
        specialists = list(Specialist.objects.filter(is_active=True))
        for specialist in specialists:
            if specialist.photo:
                specialist.display_photo_url = specialist.photo.url
            else:
                specialist.display_photo_url = "/static/img/about-history.jpg"
    except (OperationalError, ProgrammingError):
        specialists = []

    if specialists:
        return specialists[:limit] if limit else specialists

    fallback = FALLBACK_SPECIALISTS[:limit] if limit else FALLBACK_SPECIALISTS
    return [type("SpecialistFallback", (), item)() for item in fallback]


def get_services(limit=None):
    try:
        services = list(Service.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError):
        services = []
    if services:
        return services[:limit] if limit else services
    data = [type("ServiceFallback", (), item)() for item in FALLBACK_SERVICES]
    return data[:limit] if limit else data


def get_memberships():
    try:
        memberships = list(Membership.objects.prefetch_related("included_services"))
    except (OperationalError, ProgrammingError):
        memberships = []
    if memberships:
        return memberships
    return [type("MembershipFallback", (), item)() for item in FALLBACK_MEMBERSHIPS]


def get_whatsapp_link(booking):
    phone = "996700000000"  # поставь сюда свой номер без + и пробелов

    specialist_name = (
        booking.specialist.full_name
        if getattr(booking, "specialist", None)
        else "Не выбран"
    )

    message = (
        " Новая запись в Tunuk Spa\n\n"
        f" Имя: {booking.client.full_name}\n"
        f" Телефон: {booking.client.phone}\n"
        f" Услуга: {booking.service.title}\n"
        f" Дата: {booking.date}\n"
        f" Время: {booking.time}\n"
        f" Специалист: {specialist_name}"
    )

    return f"https://wa.me/{phone}?text={quote(message)}"


def index(request):
    return render(
        request,
        "index.html",
        {
            "contact_info": get_contact_info(),
            "services_list": get_services(limit=6),
            "page_texts": get_page_texts("index"),
            "gallery_images": get_gallery("index"),
            "reviews": get_reviews(limit=6),
            "specialists": get_specialists(limit=4),
        },
    )

def about(request):
    return render(
        request,
        "about.html",
        {
            "about_content": get_about_content(),
            "contact_info": get_contact_info(),
            "gallery_images": get_gallery("about"),
            "page_texts": get_page_texts("about"),
        },
    )


def services(request):
    return render(
        request,
        "services.html",
        {
            "contact_info": get_contact_info(),
            "services_list": get_services(),
            "faqs": get_faqs(limit=6),
            "page_texts": get_page_texts("services"),
            "gallery_images": get_gallery("services"),
        },
    )


def pricing(request):
    return render(
        request,
        "pricing.html",
        {
            "contact_info": get_contact_info(),
            "memberships": get_memberships(),
            "page_texts": get_page_texts("pricing"),
        },
    )


def add_review(request):
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("/#reviews")
    else:
        form = ReviewForm(initial={"rating": 5})

    return render(
        request,
        "add_review.html",
        {
            "form": form,
            "contact_info": get_contact_info(),
        },
    )


def booking(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            whatsapp_link = get_whatsapp_link(booking)
            return redirect(whatsapp_link)
    else:
        form = BookingForm()

    return render(
        request,
        "booking.html",
        {
            "form": form,
            "contact_info": get_contact_info(),
            "page_texts": get_page_texts("booking"),
        },
    )


@staff_member_required
def client_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    clients = Client.objects.select_related("membership").all().order_by("full_name")

    if query:
        clients = clients.filter(
            Q(full_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(email__icontains=query)
        )

    if status:
        clients = clients.filter(status=status)

    return render(
        request,
        "clients.html",
        {
            "clients": clients,
            "query": query,
            "status": status,
            "status_choices": Client.STATUS_CHOICES,
            "contact_info": get_contact_info(),
        },
    )


@staff_member_required
def client_add(request):
    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Клиент успешно добавлен.")
            return redirect("client_list")
    else:
        form = ClientForm()

    return render(
        request,
        "client_form.html",
        {
            "form": form,
            "title": "Добавить клиента",
            "button_text": "Сохранить клиента",
            "contact_info": get_contact_info(),
        },
    )


@staff_member_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)

    if request.method == "POST":
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, "Данные клиента обновлены.")
            return redirect("client_list")
    else:
        form = ClientForm(instance=client)

    return render(
        request,
        "client_form.html",
        {
            "form": form,
            "title": "Редактировать клиента",
            "button_text": "Сохранить изменения",
            "client": client,
            "contact_info": get_contact_info(),
        },
    )


@staff_member_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)

    if request.method == "POST":
        client.delete()
        messages.success(request, "Клиент удалён.")
        return redirect("client_list")

    return render(
        request,
        "client_confirm_delete.html",
        {
            "client": client,
            "contact_info": get_contact_info(),
        },
    )


def booking_success(request):
    return render(
        request,
        "booking_success.html",
        {
            "contact_info": get_contact_info(),
        },
    )