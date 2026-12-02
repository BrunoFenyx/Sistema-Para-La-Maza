import json

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .forms import TaskForm
from .models import Feedback, Task


def loginView(request):
    if request.user.is_authenticated:
        return redirect('kanban_board')

    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('kanban_board')

        error = 'Usuario o contraseña incorrectos.'

    return render(request, 'login.html', {'error': error})


def logoutView(request):
    logout(request)
    return redirect('login')


@login_required
def userPanel(request):
    perfil = request.user

    edad = None
    if perfil.birth_date:
        hoy = timezone.localdate()
        edad = hoy.year - perfil.birth_date.year - (
            (hoy.month, hoy.day) < (perfil.birth_date.month, perfil.birth_date.day)
        )

    return render(request, 'userPanel.html', {
        'perfil': perfil,
        'edad': edad,
    })


@login_required
def changePassword(request):
    if request.method != 'POST':
        return redirect('userPanel')

    perfil = request.user
    actual = request.POST.get('current_password', '')
    nueva = request.POST.get('new_password', '')
    confirmar = request.POST.get('confirm_password', '')

    if perfil.has_usable_password() and not perfil.check_password(actual):
        messages.error(request, 'La contraseña actual es incorrecta.')
        return redirect('userPanel')

    if not nueva:
        messages.error(request, 'La nueva contraseña no puede estar vacía.')
        return redirect('userPanel')

    if nueva != confirmar:
        messages.error(request, 'Las contraseñas nuevas no coinciden.')
        return redirect('userPanel')

    perfil.set_password(nueva)
    perfil.save(update_fields=['password'])
    update_session_auth_hash(request, perfil)
    messages.success(request, 'Contraseña actualizada correctamente.')
    return redirect('userPanel')


COLUMNAS_KANBAN = [
    {
        'key': Task.STATUS_RECEPCION,
        'label': 'Recepción de artículos',
        'border': 'info',
        'header': 'bg-info-subtle border-info-subtle text-info-emphasis',
        'badge': 'bg-info text-dark',
    },
    {
        'key': Task.STATUS_EVALUACION,
        'label': 'Evaluación de editorial',
        'border': 'warning',
        'header': 'bg-warning-subtle border-warning-subtle text-warning-emphasis',
        'badge': 'bg-warning text-dark',
    },
    {
        'key': Task.STATUS_CORRECCIONES,
        'label': 'Pendiente de correcciones',
        'border': 'danger',
        'header': 'bg-danger-subtle border-danger-subtle text-danger-emphasis',
        'badge': 'bg-danger',
    },
    {
        'key': Task.STATUS_APROBADOS,
        'label': 'Aprobados',
        'border': 'success',
        'header': 'bg-success-subtle border-success-subtle text-success-emphasis',
        'badge': 'bg-success',
    },
    {
        'key': Task.STATUS_LISTOS,
        'label': 'Listos para publicar',
        'border': 'primary',
        'header': 'bg-primary-subtle border-primary-subtle text-primary-emphasis',
        'badge': 'bg-primary',
    },
    {
        'key': Task.STATUS_PUBLICADOS,
        'label': 'Publicados',
        'border': 'dark',
        'header': 'bg-dark-subtle border-dark-subtle text-dark-emphasis',
        'badge': 'bg-dark',
    },
]


def _kanban_context(form=None):
    columnas = [
        {**columna, 'tareas': []}
        for columna in COLUMNAS_KANBAN
    ]
    por_estado = {columna['key']: columna for columna in columnas}

    for tarea in Task.objects.all():
        columna = por_estado.get(tarea.status)
        if columna is not None:
            columna['tareas'].append(tarea)

    return {
        'columnas': columnas,
        'form': form if form is not None else TaskForm(),
    }


@login_required
def kanban_board(request):
    return render(request, 'kanban_board.html', _kanban_context())


@login_required
@require_POST
def kanban_create_task(request):
    form = TaskForm(request.POST)

    if form.is_valid():
        form.save()
        messages.success(request, 'Tarea creada correctamente.')
        return redirect('kanban_board')

    context = _kanban_context(form)
    context['abrir_modal_tarea'] = True
    return render(request, 'kanban_board.html', context)


@login_required
@require_POST
def kanban_update_status(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON mal formado'}, status=400)

    tarea_id = data.get('tarea_id')
    nuevo_estado = data.get('nuevo_estado')

    if not tarea_id or nuevo_estado not in dict(Task.STATUS_CHOICES):
        return JsonResponse({'error': 'Datos inválidos'}, status=400)

    try:
        tarea = Task.objects.get(id=int(tarea_id))
    except (Task.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'error': 'Tarea no encontrada'}, status=404)

    tarea.status = nuevo_estado
    tarea.save(update_fields=['status'])

    return JsonResponse({
        'ok': True,
        'tarea_id': tarea.id,
        'nuevo_estado': nuevo_estado,
    })


def _serializar_feedback(feedback):
    return {
        'id': feedback.id,
        'usuario': feedback.user.username if feedback.user else 'Anónimo',
        'comentario': feedback.comment,
        'fecha': timezone.localtime(feedback.created_at).strftime('%d/%m/%Y %H:%M'),
        'fecha_iso': feedback.created_at.isoformat(),
    }


@login_required
@require_GET
def kanban_feedback_list(request, tarea_id):
    tarea = get_object_or_404(Task, id=tarea_id)
    feedbacks = tarea.feedbacks.select_related('user').all()

    return JsonResponse({
        'ok': True,
        'tarea_id': tarea.id,
        'tarea': tarea.name,
        'descripcion': tarea.description,
        'drive_link': tarea.drive_link,
        'comentarios': [_serializar_feedback(f) for f in feedbacks],
    })


@login_required
@require_POST
def kanban_feedback_create(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON mal formado'}, status=400)

    tarea_id = data.get('tarea_id')
    comentario = (data.get('comentario') or '').strip()

    if not tarea_id or not comentario:
        return JsonResponse({'error': 'Faltan campos requeridos: tarea_id y comentario'}, status=400)

    try:
        tarea = Task.objects.get(id=int(tarea_id))
    except (Task.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'error': 'Tarea no encontrada'}, status=404)

    feedback = Feedback.objects.create(
        task=tarea,
        user=request.user,
        comment=comentario,
    )

    return JsonResponse({'ok': True, 'comentario': _serializar_feedback(feedback)})
