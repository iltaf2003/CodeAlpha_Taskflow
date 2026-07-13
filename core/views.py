from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm

from .models import Project, Task, Comment
from .forms import RegisterForm, ProjectForm, TaskForm


def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")

    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard")

    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form})


def user_logout(request):
    logout(request)
    return redirect("home")


@login_required
def dashboard(request):

    total_projects = Project.objects.filter(
        created_by=request.user
    ).count()

    total_tasks = Task.objects.filter(
        assigned_to=request.user
    ).count()

    completed_tasks = Task.objects.filter(
        assigned_to=request.user,
        status="Done"
    ).count()

    context = {
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
    }

    return render(request, "dashboard.html", context)


@login_required
def project_list(request):

    projects = Project.objects.filter(
        created_by=request.user
    )

    return render(
        request,
        "projects/project_list.html",
        {
            "projects": projects
        }
    )


@login_required
def create_project(request):

    if request.method == "POST":

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            form.save_m2m()

            return redirect("projects")

    else:

        form = ProjectForm()

    return render(
        request,
        "projects/create_project.html",
        {
            "form": form
        }
    )


@login_required
def project_detail(request, project_id):

    project = get_object_or_404(
        Project,
        id=project_id,
        created_by=request.user
    )

    tasks = Task.objects.filter(project=project)

    return render(
        request,
        "projects/project_detail.html",
        {
            "project": project,
            "tasks": tasks
        }
    )


@login_required
def create_task(request, project_id):

    project = get_object_or_404(
        Project,
        id=project_id,
        created_by=request.user
    )

    if request.method == "POST":

        form = TaskForm(request.POST)

        if form.is_valid():

            task = form.save(commit=False)
            task.project = project
            task.save()

            return redirect(
                "project_detail",
                project_id=project.id
            )

    else:

        form = TaskForm()

    return render(
        request,
        "projects/create_task.html",
        {
            "form": form,
            "project": project
        }
    )


@login_required
def edit_task(request, task_id):

    task = get_object_or_404(Task, id=task_id)

    if request.method == "POST":

        form = TaskForm(
            request.POST,
            instance=task
        )

        if form.is_valid():

            form.save()

            return redirect(
                "project_detail",
                project_id=task.project.id
            )

    else:

        form = TaskForm(instance=task)

    return render(
        request,
        "projects/edit_task.html",
        {
            "form": form,
            "task": task
        }
    )

@login_required
def delete_task(request, task_id):

    task = get_object_or_404(Task, id=task_id)

    project_id = task.project.id

    task.delete()

    return redirect(
        "project_detail",
        project_id=project_id
    )