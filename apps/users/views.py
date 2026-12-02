from functools import wraps

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import UserForm
from .models import NewUser


def solo_superusuario(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_superuser:
            messages.error(request, 'No tenés permisos para administrar usuarios.')
            return redirect('kanban_board')

        return view_func(request, *args, **kwargs)

    return _wrapped_view


@solo_superusuario
def users_panel(request):
    usuarios = NewUser.objects.select_related('area').order_by('username')
    return render(request, 'users_panel.html', {'usuarios': usuarios})


@solo_superusuario
def user_create(request):
    form = UserForm(request.POST or None, crear=True)

    if request.method == 'POST' and form.is_valid():
        usuario = form.save(commit=False)
        usuario.set_password(form.cleaned_data['password'])
        usuario.save()
        messages.success(request, 'Usuario creado correctamente.')
        return redirect('users_panel')

    return render(request, 'user_form.html', {'form': form, 'modo': 'crear'})


@solo_superusuario
def user_edit(request, user_id):
    usuario = get_object_or_404(NewUser, id=user_id)
    form = UserForm(request.POST or None, instance=usuario)

    if request.method == 'POST' and form.is_valid():
        usuario = form.save(commit=False)
        password = form.cleaned_data.get('password')
        if password:
            usuario.set_password(password)
        usuario.save()
        messages.success(request, 'Usuario actualizado correctamente.')
        return redirect('users_panel')

    return render(request, 'user_form.html', {
        'form': form,
        'modo': 'editar',
        'usuario': usuario,
    })
