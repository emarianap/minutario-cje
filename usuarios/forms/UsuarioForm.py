from ..models import Usuario
from django import forms


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(render_value=False),
        required=False,
        help_text=""
    )

    class Meta:
        model = Usuario
        fields = ['username','dependencia','is_active','password']

    def save(self, commit=True):
        usuario = super().save(commit=False)
        pwd = self.cleaned_data.get('password')
        if pwd:  # si el usuario escribió uno, lo hasheamos
            usuario.set_password(pwd)
        if commit:
            usuario.save()
        return usuario
