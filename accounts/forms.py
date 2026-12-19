from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class BootstrapFormMixin:
    """Добавляет Bootstrap-классы полям формы."""

    def apply_bootstrap_classes(self):
        for field in self.fields.values():
            existing = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{existing} form-control".strip()


class SignUpForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(
        required=False,
        label="Email (необязательно)",
        widget=forms.EmailInput(attrs={"placeholder": "name@example.com"}),
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["username"].widget.attrs["placeholder"] = "Придумайте логин"
        self.fields["password1"].label = "Пароль"
        self.fields["password1"].widget.attrs["placeholder"] = "Минимум 8 символов"
        self.fields["password2"].label = "Подтвердите пароль"
        self.fields["password2"].widget.attrs["placeholder"] = "Повторите пароль"
        self.apply_bootstrap_classes()


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["username"].widget.attrs["placeholder"] = "Введите логин"
        self.fields["password"].label = "Пароль"
        self.fields["password"].widget.attrs["placeholder"] = "Введите пароль"
        self.apply_bootstrap_classes()
