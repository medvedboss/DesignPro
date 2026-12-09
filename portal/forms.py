import os
import re
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Application, Category

User = get_user_model()
ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp'}
MAX_IMAGE_SIZE = 2 * 1024 * 1024


def validate_image_file(image):
    if not image:
        return image
    ext = os.path.splitext(image.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise forms.ValidationError('Допустимые форматы файла: jpg, jpeg, png, bmp.')
    if image.size > MAX_IMAGE_SIZE:
        raise forms.ValidationError('Размер файла не должен превышать 2 МБ.')
    return image

class RegisterForm(UserCreationForm):
    full_name = forms.CharField(
        label='ФИО',
        max_length=255,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'}),
    )
    username = forms.CharField(
        label='Логин',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ivanov2026'}),
    )
    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'}),
    )
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('full_name', 'username', 'email', 'consent')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Повтор пароля'
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if not re.fullmatch(r'[А-Яа-яЁё\s-]+', full_name):
            raise forms.ValidationError('ФИО должно содержать только кириллицу, пробелы и дефис.')
        return full_name

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not re.fullmatch(r'[A-Za-z0-9]+', username):
            raise forms.ValidationError('Логин может содержать только латинские буквы и цифры.')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Пользователь с таким логином уже зарегистрирован.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже зарегистрирован.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.full_name = self.cleaned_data['full_name']
        user.email = self.cleaned_data['email']
        user.consent = self.cleaned_data['consent']
        if commit:
            user.save()
        return user

class ApplicationCreateForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ('title', 'description', 'category', 'photo')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Дизайн-проект двухкомнатной квартиры',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Опишите пожелания по стилю, площади и комнатам',
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.jpg,.jpeg,.png,.bmp',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.all().order_by('name')
        self.fields['category'].empty_label = 'Выберите категорию'

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        return validate_image_file(photo)

class ApplicationInProgressForm(forms.ModelForm):
    admin_comment = forms.CharField(
        label='Комментарий администратора',
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Укажите комментарий по принятию заявки в работу',
        }),
    )

    class Meta:
        model = Application
        fields = ('admin_comment',)


class ApplicationDoneForm(forms.ModelForm):
    design_image = forms.ImageField(
        label='Изображение готового дизайна',
        required=True,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': '.jpg,.jpeg,.png,.bmp',
        }),
    )

    class Meta:
        model = Application
        fields = ('design_image',)

    def clean_design_image(self):
        image = self.cleaned_data.get('design_image')
        return validate_image_file(image)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Ландшафтный дизайн',
            }),
        }