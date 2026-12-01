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
        fields = ['username','is_active','password']

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        self._password_anterior = instance.password if instance and instance.pk else ''
        super().__init__(*args, **kwargs)
        self.fields['password'].required = not bool(instance and instance.pk)
        self.fields['password'].widget.attrs['autocomplete'] = 'new-password'

    def save(self, commit=True):
        usuario = super().save(commit=False)
        pwd = self.cleaned_data.get('password')
        if pwd:  # si el usuario escribió uno, lo hasheamos
            usuario.set_password(pwd)
        else:
            usuario.password = self._password_anterior
        if commit:
            usuario.save()
        return usuario
