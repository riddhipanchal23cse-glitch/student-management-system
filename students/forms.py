from django import forms
from django.contrib.auth.models import User
from .models import Student, Contact ,Blog , Comment 

class StudentForm(forms.ModelForm):

    class Meta:
        model = Student
        fields = ['name','email', 'phone', 'course', 'gender', 'address']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Full Name'
            }),
            
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Mobile Number',
                'type': 'tel',
                'maxlength': '10',
                'pattern': '[0-9]{10}',
                'title': 'Enter exactly 10 digits'
            }),
            'email': forms.EmailInput(attrs={'class': 'form-control','placeholder': 'Enter Student Email'}),
            'course': forms.Select(attrs={
                'class': 'form-control'
            }),

            'gender': forms.Select(attrs={
                'class': 'form-control'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter Address'
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"]

        if not name.replace(" ", "").isalpha():
            raise forms.ValidationError(
                "Name should contain only alphabets."
            )

        return name

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()

        if not phone.isdigit():
            raise forms.ValidationError(
                "Phone number should contain only digits."
            )

        if len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must be exactly 10 digits."
            )
        return phone

class RegisterForm(forms.Form):

    # NEW : the user chooses Teacher or Student while registering
    ROLE_CHOICES = [
        ("teacher", "Teacher"),
        ("student", "Student"),
    ]

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.RadioSelect,
        initial="teacher",
        label="Registration Type"
    )

    username = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Username'
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Email'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Password'
        })
    )

    def clean_username(self):
        username = self.cleaned_data["username"]

        if not username.isalnum():
            raise forms.ValidationError(
                "Username can contain only letters and numbers."
        )   
        return username
class ContactForm(forms.ModelForm):

    class Meta:
        model = Contact
        fields = ['name', 'relationship', 'phone']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Contact Name'
            }),

            'relationship': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Father / Mother / Friend'
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Phone Number'
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"]

        if not phone.isdigit():
            raise forms.ValidationError(
                "Phone number should contain only digits."
            )

        if len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must be exactly 10 digits."
            )

        return phone


class ForgotPasswordForm(forms.Form):

    username = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter Username"
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter Registered Email"
        })
    )


class ResetPasswordForm(forms.Form):

    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Enter New Password"
        })
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Confirm New Password"
        })
    )
class BlogForm(forms.ModelForm):

    class Meta:
        model = Blog
        fields = [
            "title",
            "content"
        ]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = [
            "comment"
        ]
