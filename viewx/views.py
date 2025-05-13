from importlib import import_module

from django.contrib.auth.decorators import login_required
from django.forms import modelform_factory
from django.urls import reverse_lazy

from generics import generic_views as g
from generics.forms import GenericForm


def get_model_title(model_name):
    return ''.join(l for l in model_name.title() if not l == '-')


def get_views(app):
    return import_module(f'{app}.models')


def get_model(app, model_name):
    models = get_views(app)
    model_title = get_model_title(model_name)
    return getattr(models, model_title)


def get_form(model_class: str):
    return modelform_factory(
        model_class,
        fields = '__all__',
        form = GenericForm
    )

@login_required
def list_view(request, app, model):
    model_class = get_model(app, model)
    view = g.ListView
    return view.as_view(
        model = model_class,
        title = g.get_model_plural_title(model_class),
        ordering = '-id',
        show_detail_btn = False,
        add_url = reverse_lazy('create_view', kwargs = {
            'app': app,
            'model': model
        })
    )(request)


@login_required
def create_view(request, app, model):
    model_class = get_model(app, model)
    view = g.CreateView
    return view.as_view(
        model = model_class,
        form_class = get_form(model_class),
        title = f'Nuevo {g.get_model_title(model_class)}',
        success_url = reverse_lazy('list_view', kwargs = {
            'app': app,
            'model': model
        })
    )(request)


@login_required
def update_view(request, app, model, pk):
    model_class = get_model(app, model)
    view = g.UpdateView
    return view.as_view(
        model = model_class,
        form_class = get_form(model_class),
        title = f'Actualizar {g.get_model_title(model_class)}',
        success_url = reverse_lazy('list_view', kwargs = {
            'app': app,
            'model': model
        })
    )(request, pk = pk)


@login_required
def delete_view(request, app, model, pk):
    model_class = get_model(app, model)
    view = g.DeleteView
    return view.as_view(
        model = model_class,
        success_url = reverse_lazy('list_view', kwargs = {
            'app': app,
            'model': model
        })
    )(request, pk = pk)


@login_required
def detail_view(request, app, model, pk):
    model_class = get_model(app, model)
    view = g.DetailView
    return view.as_view(
        model = model_class
    )(request, pk = pk)
