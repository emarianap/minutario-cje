from django import forms
from ..models import Usuario
from ..accesos import MINUTARIOS, areas_usuario, inicio_usuario, es_administrador


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput(render_value=False), required=False)
    minutarios = forms.MultipleChoiceField(label='Minutarios permitidos', choices=MINUTARIOS, widget=forms.CheckboxSelectMultiple, required=True)
    minutario_inicio = forms.ChoiceField(label='Minutario de inicio', choices=[('', 'Selecciona un minutario')]+list(MINUTARIOS))

    class Meta:
        model = Usuario
        fields = ['username', 'password', 'is_active', 'minutarios', 'minutario_inicio']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        saved = bool(self.instance.pk)
        self._password_anterior = self.instance.password if saved else ''
        self._username_anterior = self.instance.username if saved else ''
        self.fields['password'].required = not saved
        self.fields['password'].max_length = 72
        self.fields['password'].widget.attrs['autocomplete'] = 'new-password'
        if saved:
            self.fields['username'].disabled = True
            self.initial['minutarios'] = [key for key, label in MINUTARIOS if key in areas_usuario(self.instance)]
            self.initial['minutario_inicio'] = inicio_usuario(self.instance)
            if es_administrador(self.instance) and self.instance.is_active:
                self.fields['is_active'].disabled = True
        elif not self.is_bound:
            self.initial.update(minutarios=['general'], minutario_inicio='general')
        self.fields['minutarios'].error_messages['required'] = 'Selecciona al menos un minutario.'

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if not self.instance.pk and username.lower() in ('mpazos', 'admin'):
            raise forms.ValidationError('Ese nombre está reservado para administración.')
        qs = Usuario.objects.filter(username__iexact=username)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe una cuenta con ese nombre de usuario.')
        return username

    def clean_password(self):
        value = self.cleaned_data.get('password', '')
        if value and len(value.encode('utf-8')) > 72:
            raise forms.ValidationError('La contraseña debe ocupar como máximo 72 bytes en UTF-8.')
        return value

    def clean(self):
        cleaned = super().clean()
        areas = cleaned.get('minutarios') or []
        first = cleaned.get('minutario_inicio')
        if first and first not in areas:
            self.add_error('minutario_inicio', 'Elige un minutario que esté marcado en los accesos permitidos.')
        if self.instance.pk and es_administrador(self.instance) and not cleaned.get('is_active'):
            self.add_error('is_active', 'La cuenta de administración debe permanecer habilitada.')
        if self.instance.pk and self._username_anterior.lower() == 'admin' and set(areas) != {key for key, label in MINUTARIOS}:
            self.add_error('minutarios', 'La cuenta admin conserva acceso a todos los minutarios.')
        return cleaned

    def save(self, commit=True):
        usuario = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            usuario.set_password(password)
        else:
            usuario.password = self._password_anterior
        if commit:
            usuario.save()
        return usuario
