from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Complaint, Notice

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleImageField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        if len(files) > 5:
            raise forms.ValidationError("You can upload a maximum of five images.")
        return [super(MultipleImageField, self).clean(item, initial) for item in files]

class UserSignupForm(UserCreationForm):
    email = forms.EmailField()
    first_name = forms.CharField(max_length=150, label="Full name")
    phone = forms.CharField(max_length=20)

    class Meta:
        model = User
        fields = ("first_name", "username", "email", "phone", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "USER"
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
        return user

class UserLoginForm(forms.Form):
    username = forms.CharField(label="Email address or username")
    password = forms.CharField(widget=forms.PasswordInput)

class ComplaintForm(forms.ModelForm):
    images = MultipleImageField(required=False, widget=MultipleFileInput(attrs={"multiple": True}))

    class Meta:
        model = Complaint
        fields = ("title", "category", "location", "priority", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

class ComplaintUpdateForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("status", "admin_remarks")

class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ("title", "message", "is_published")
