from django import forms
from django.utils import timezone

from .models import Booking, Client, Review, Service, Specialist


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            "full_name",
            "phone",
            "email",
            "birth_date",
            "membership",
            "membership_end_date",
            "status",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "ФИО клиента"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+996..."}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "example@mail.com"}),
            "birth_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}, format="%Y-%m-%d"),
            "membership": forms.Select(attrs={"class": "form-control"}),
            "membership_end_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}, format="%Y-%m-%d"),
            "status": forms.Select(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["birth_date"].input_formats = ["%Y-%m-%d"]
        self.fields["membership_end_date"].input_formats = ["%Y-%m-%d"]

class BookingForm(forms.Form):
    full_name = forms.CharField(
        label="Ваше имя",
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Введите имя"}),
    )
    phone = forms.CharField(
        label="Телефон",
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "+996..."}),
    )
    email = forms.EmailField(
        label="Email",
        required=False,
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "example@mail.com"}),
    )
    service = forms.ModelChoiceField(
        label="Выберите услугу",
        queryset=Service.objects.none(),
        empty_label="Выберите услугу",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    date = forms.DateField(
        label="Дата",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    time = forms.TimeField(
        label="Время",
        widget=forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
    )
    specialist = forms.ModelChoiceField(
        label="Специалист",
        queryset=Specialist.objects.none(),
        required=False,
        empty_label="Выберите специалиста",
        widget=forms.Select(attrs={"class": "form-control"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_active=True)
        self.fields["specialist"].queryset = Specialist.objects.filter(is_active=True)

    def clean_date(self):
        value = self.cleaned_data["date"]
        if value < timezone.localdate():
            raise forms.ValidationError("Нельзя выбрать прошедшую дату.")
        return value

    def save(self):
        full_name = self.cleaned_data["full_name"]
        phone = self.cleaned_data["phone"]
        email = self.cleaned_data["email"]

        client, created = Client.objects.get_or_create(
            phone=phone,
            defaults={
                "full_name": full_name,
                "email": email,
            },
        )

        if not created:
            client.full_name = full_name
            client.email = email
            client.save()

        booking = Booking.objects.create(
            client=client,
            service=self.cleaned_data["service"],
            date=self.cleaned_data["date"],
            time=self.cleaned_data["time"],
            specialist=self.cleaned_data["specialist"],
            status="pending",
        )
        return booking


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["name", "city", "rating", "text"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ваше имя"}),
            "city": forms.TextInput(attrs={"class": "form-control", "placeholder": "Город"}),
            "rating": forms.Select(
                choices=[(5, "5 — отлично"), (4, "4 — хорошо"), (3, "3 — нормально"), (2, "2 — плохо"), (1, "1 — очень плохо")],
                attrs={"class": "form-control"},
            ),
            "text": forms.Textarea(attrs={"class": "form-control", "placeholder": "Напишите ваш отзыв", "rows": 5}),
        }

    def clean_rating(self):
        rating = self.cleaned_data["rating"]
        if rating < 1 or rating > 5:
            raise forms.ValidationError("Оценка должна быть от 1 до 5.")
        return rating
