from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class InscriptionForm(forms.Form):
    nom = forms.CharField(label="Nom", max_length=100)
    email = forms.EmailField(label="Email")
    pass_field = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    confirm_password = forms.CharField(label="Confirmer le mot de passe", widget=forms.PasswordInput)
    typeUser = forms.ChoiceField(choices=[('Magasinier', 'Magasinier'), ('Caissier', 'Caissier')])

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Cet email est déjà utilisé.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("pass_field")
        confirm = cleaned_data.get("confirm_password")

        if password and confirm and password != confirm:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
