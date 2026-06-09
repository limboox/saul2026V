from django.shortcuts import render, redirect
from .models import Persona


def dashboard(request):

    return render(request, 'dashboard.html')


def listar_personas(request):

    personas = Persona.objects.all()

    return render(request, 'personas/listar.html', {
        'personas': personas
    })


def crear_persona(request):

    if request.method == 'POST':

        Persona.objects.create(
            dni=request.POST['dni'],
            nombres=request.POST['nombres'],
            apellidos=request.POST['apellidos']
        )

        return redirect('listar_personas')

    return render(request, 'personas/crear.html')

def editar_persona(request, id):

    persona = Persona.objects.get(id=id)

    if request.method == 'POST':

        persona.dni = request.POST['dni']
        persona.nombres = request.POST['nombres']
        persona.apellidos = request.POST['apellidos']

        persona.save()

        return redirect('listar_personas')

    return render(request,
    'personas/editar.html', {
        'persona': persona
    })

def eliminar_persona(request, id):

    persona = Persona.objects.get(id=id)

    persona.delete()

    return redirect('listar_personas')