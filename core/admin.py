from django.contrib import admin, messages
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html

from .models import (
    AboutCenterContent,
    Booking,
    Client,
    ContactInfo,
    FAQ,
    GalleryImage,
    Membership,
    PageText,
    Review,
    Service,
    Specialist,
)
admin.site.site_header = "Tunuk Spa — управление сайтом"
admin.site.site_title = "Tunuk Spa Admin"
admin.site.index_title = "Контент и записи"


class OpenEditActionMixin:
    @admin.action(description="Открыть выбранную запись для редактирования")
    def open_for_editing(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(request, "Выберите одну запись, чтобы открыть её для редактирования.", level=messages.WARNING)
            return
        obj = queryset.first()
        url = reverse(f"admin:{obj._meta.app_label}_{obj._meta.model_name}_change", args=[obj.pk])
        return HttpResponseRedirect(url)


class ToggleActiveMixin(OpenEditActionMixin):
    @admin.action(description="Включить показ выбранных")
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Обновлено записей: {updated}")

    @admin.action(description="Отключить показ выбранных")
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Обновлено записей: {updated}")


class SingletonAdmin(admin.ModelAdmin):
    save_on_top = True

    def has_add_permission(self, request):
        return self.model.objects.count() < 1

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.objects.first()
        if obj:
            url = reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change", args=[obj.pk])
        else:
            url = reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_add")
        return HttpResponseRedirect(url)


@admin.register(Service)
class ServiceAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "title", "preview", "is_active")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True

    fieldsets = (
        ("Основное", {"fields": ("title", "description", "is_active")}),
        ("Фото", {"fields": ("image", "preview")}),
    )
    readonly_fields = ("preview",)

    def preview(self, obj):
        if obj.display_image_url:
            return format_html('<img src="{}" style="width:90px;height:60px;object-fit:cover;border-radius:10px;" />', obj.display_image_url)
        return "—"

    preview.short_description = "Фото"


@admin.register(Specialist)
class SpecialistAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "full_name", "position", "specialization", "is_active")
    list_editable = ("is_active",)
    list_filter = ("is_active", "position")
    search_fields = ("full_name", "position", "specialization")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True


@admin.register(Membership)
class MembershipAdmin(OpenEditActionMixin, admin.ModelAdmin):
    list_display = ("id", "name", "price", "duration_days")
    list_editable = ("price", "duration_days")
    search_fields = ("name", "description")
    filter_horizontal = ("included_services",)
    actions = ("open_for_editing",)
    save_on_top = True


@admin.register(Client)
class ClientAdmin(OpenEditActionMixin, admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "email", "membership", "status", "membership_end_date")
    list_editable = ("status", "membership_end_date")
    list_filter = ("status", "membership")
    search_fields = ("full_name", "phone", "email")
    actions = ("open_for_editing",)
    save_on_top = True


@admin.register(Booking)
class BookingAdmin(OpenEditActionMixin, admin.ModelAdmin):
    list_display = ("id", "client", "service", "date", "time", "specialist", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "service", "date")
    search_fields = ("client__full_name", "service__title", "specialist__full_name")
    actions = ("open_for_editing", "confirm_selected", "cancel_selected")
    save_on_top = True

    @admin.action(description="Подтвердить выбранные записи")
    def confirm_selected(self, request, queryset):
        updated = queryset.update(status="confirmed")
        self.message_user(request, f"Подтверждено записей: {updated}")

    @admin.action(description="Отменить выбранные записи")
    def cancel_selected(self, request, queryset):
        updated = queryset.update(status="cancelled")
        self.message_user(request, f"Отменено записей: {updated}")


@admin.register(Review)
class ReviewAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "name", "rating", "city", "is_active", "order", "created_at")
    list_editable = ("rating", "is_active", "order")
    list_filter = ("is_active", "rating", "city")
    search_fields = ("name", "text", "city")
    ordering = ("order", "-created_at")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True


@admin.register(FAQ)
class FAQAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "question", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("question", "answer")
    ordering = ("order", "id")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True


@admin.register(ContactInfo)
class ContactInfoAdmin(SingletonAdmin):
    list_display = ("phone", "email", "address", "working_hours", "updated_at")
    fieldsets = (
        ("Основное", {"fields": ("phone", "email", "address", "working_hours")}),
        ("Карта", {"fields": ("map_link", "map_embed")}),
    )


@admin.register(GalleryImage)
class GalleryImageAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "title", "thumb", "page", "order", "is_active")
    list_editable = ("page", "order", "is_active")
    list_filter = ("page", "is_active")
    search_fields = ("title", "alt_text")
    ordering = ("page", "order", "id")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True
    readonly_fields = ("thumb",)

    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width:90px;height:60px;object-fit:cover;border-radius:10px;" />', obj.image.url)
        return "—"

    thumb.short_description = "Фото"


@admin.register(PageText)
class PageTextAdmin(ToggleActiveMixin, admin.ModelAdmin):
    list_display = ("id", "page", "section", "title", "is_active")
    list_editable = ("is_active",)
    list_filter = ("page", "is_active")
    search_fields = ("section", "title", "subtitle", "body")
    actions = ("open_for_editing", "make_active", "make_inactive")
    save_on_top = True


@admin.register(AboutCenterContent)
class AboutCenterContentAdmin(SingletonAdmin):
    fieldsets = (
        ("История", {"fields": ("history_title", "history_text")}),
        ("Миссия", {"fields": ("mission_title", "mission_text")}),
        ("Преимущества", {"fields": ("advantages_title",)}),
        ("Карточка 1", {"fields": ("advantage_one_title", "advantage_one_text")}),
        ("Карточка 2", {"fields": ("advantage_two_title", "advantage_two_text")}),
        ("Карточка 3", {"fields": ("advantage_three_title", "advantage_three_text")}),
        ("Карточка 4", {"fields": ("advantage_four_title", "advantage_four_text")}),
    )
