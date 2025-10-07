from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Record
from .forms import SignUpForm, AddRecordForm
from django.contrib.auth.decorators import login_required
from .decorators import allowed_roles
from django.contrib.auth.models import Group
from rest_framework import viewsets
from .serializers import RecordSerializer
from rest_framework.permissions import IsAuthenticated
from .authentication import BrowsableJWTAuthentication
from rest_framework.authentication import BasicAuthentication, SessionAuthentication


class RecordViewSet(viewsets.ModelViewSet):
    queryset = Record.objects.all()
    serializer_class = RecordSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [BrowsableJWTAuthentication, BasicAuthentication, SessionAuthentication]

# Create your views here.
def home(request):
    records = Record.objects.all()
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Success")
            return redirect('home')
        else:
            messages.success(request, 'Login failed.')
            return redirect('home')
    return render(request, 'home.html', {'records': records})


def register(request):
    form = SignUpForm()
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            viewer_group = Group.objects.get(name='viewer')
            user.groups.add(viewer_group)

            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'Successfully registered')
            return redirect('home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
            return render(request, 'register.html', {'form': form})
    return render(request, 'register.html', {'form':form})


def logout_user(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "Logged out")
        return redirect('home')


@allowed_roles(['editor', 'admin'])
def add_record(request):
    form = AddRecordForm()
    if request.user.is_authenticated:
        if request.method == "POST":
            form = AddRecordForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Record added')
                return redirect('home')
            else:
                messages.success(request, 'Record saving failed')
                return redirect('home')
        return render(request, 'add_record.html', {'form': form})
    messages.success(request, 'You need to be logged in to add a record')
    return redirect('home')


@allowed_roles(['viewer', 'editor', 'admin'])
def view_record(request, pk):
    if request.user.is_authenticated:
        record = Record.objects.get(id=pk)
        return render(request, 'view_record.html', {'record':record})
    messages.success(request, 'You must be logged in to view records')
    return redirect('home')


@allowed_roles(['editor', 'admin'])
def update_record(request, pk):
    if request.user.is_authenticated:
        current_form = Record.objects.get(id=pk)
        form = AddRecordForm(request.POST or None, instance=current_form)
        if request.method == "POST":
            if form.is_valid():
                form.save()
                messages.success(request, "Record updated")
                return redirect('home')
            else:
                messages.success(request, "Invalid operation")
                return redirect('home')
        return render(request, 'update_record.html', {'form':form})


@allowed_roles(['admin'])
def delete_record(request, pk):
    if request.user.is_authenticated:
        form = Record.objects.get(id=pk)
        form.delete()
        messages.success(request, "Record deleted")
        return redirect('home')
    else:
        messages.success(request, 'You have to be logged in to delete request')
        return redirect('home')


def custom_permission_denied_view(request, exception=None):
    return render(request, '403.html', status=403)


