from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import CharField, Q, TextField
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.views import generic
from django_tables2 import SingleTableView
from django_tables2.export.views import ExportMixin
import django_tables2 as tables

from generics.utils.table_factory import table_factory_v2


class BaseViewMixin:
    # Establece el titulo en la plantilla.
    title = None
    icon = None

    def get_title(self):
        return self.title

    def get_icon(self):
        return self.icon



def get_model_plural_title(model):
    return model._meta.verbose_name_plural if model._meta.verbose_name_plural else model._meta.model_name


def get_model_title(model):
    return model._meta.verbose_name if model._meta.verbose_name else model._meta.model_name


def get_model_name(model):
    return model._meta.model_name if not hasattr(model,
                                                 'model_alias_name') else model.model_alias_name


def get_canonical_model_name(model):
    # name = get_model_name(model)
    url_name = f'{model._meta.app_label}_{model._meta.model_name}'
    return url_name


class BreadCrumbs:
    def get_breadcrumbs(self):
        url = 'list_view'  # get_canonical_model_name(self.model)
        return [
            {
                'url': reverse_lazy(f'{url}', kwargs = {
                    'app': self.model._meta.app_label,
                    'model': get_model_name(self.model)
                }),
                'title': self.model._meta.verbose_name_plural,
                'icon': ''
            },
            {
                'url': '', 'title': self.get_title(), 'icon': self.get_icon()
            }
        ]


class PermissionViewMixin(PermissionRequiredMixin):
    validate_permissions = True
    permission_suffix = None

    def get_permission_required(self):

        if self.validate_permissions:
            if not self.model:
                raise ModuleNotFoundError('No se declaro el atributo model.')
            name = get_canonical_model_name(self.model)
            name_sp = name.split('_')
            permission = f'.{self.permission_suffix}_'.join(name_sp)

            return (
                permission,
            )


class ListView(PermissionViewMixin, BaseViewMixin, ExportMixin, SingleTableView):
    """
    Clase generica para el paginado de Modelos.

    Note:
    -----
    Extiende de django_tables2.SingleTableView por lo que hereda todas
    sus opciones.

    Ejemplo
    -------
    from base.views import generic as g
    class TodoListView(g.ListView):
         model = Todo
         title = 'My Todos'
         table_class = TodoTable
         add_url = reverse_lazy('todo_create')
         paginate_by = 50 # Default 100
         allow_export = True
         search_fields = (
              'name',
              'created_by__name'
         )

    """

    # Por default establece una plantilla generica.
    template_name = 'generics/list.html'

    # Registros a mostrar por página.
    paginate_by = 100

    # Permite agregar un botón a la vista para exportar a CSV. Default True.
    allow_export = True

    # Establece el botón con la opción de agregar más registros
    # de este modelo (opcional).
    add_url = None
    detail_url = None
    update_url = None
    delete_url = None

    show_detail_btn = True
    show_update_btn = True
    show_delete_btn = True

    # Establece los campos donde se realizará la busqueda, si no
    # se establece tomará por default los campos tipos CharField y TextField
    # del modelo especificado.
    search_fields = None

    permission_suffix = 'view'

    fields = None

    extra_columns = None

    # todo: broken open/close principle: Avoid override this method.
    def get_table_class(self):
        """
        Return the class to use for the table.
        """
        from django.core.exceptions import ImproperlyConfigured

        if self.table_class:
            return self.table_class
        if self.model:
            fields = self.get_fields()
            # todo: Sorry, but I didn't find the best solution to avoid override table_factory and adding extra_column parameter.
            if fields is not None:
                return table_factory_v2(self.model, fields = self.get_fields(),
                                        extra_columns = self.get_extra_columns())
            else:
                return table_factory_v2(self.model, fields = self.get_fields(),
                                        extra_columns = self.get_extra_columns())
        raise ImproperlyConfigured(
            "You must either specify {0}.table_class or {0}.model".format(
                type(self).__name__)
        )

    def get_fields(self):
        return self.fields

    def get_extra_columns(self):
        extra_columns = {
            'opciones': self.get_options_column()
        }
        if self.extra_columns:
            extra_columns = {**extra_columns, **self.extra_columns}

        return extra_columns

    def get_options_column(self):
        # url_name = get_canonical_model_name(self.model)
        app_label = self.model._meta.app_label
        model_name = get_model_name(self.model)

        update_url = self.update_url  # f'{url_name}_update' if self.update_url is None else self.update_url
        delete_url = self.delete_url  # f'{url_name}_delete' if self.delete_url is None else self.delete_url
        detail_url = self.detail_url  # f'{url_name}_detail' if self.detail_url is None else self.detail_url

        return tables.TemplateColumn(
            template_name = self.get_options_template_column(),
            orderable = False,
            verbose_name = '',
            exclude_from_export = True,
            extra_context = {
                "url_update_name": update_url,
                "url_delete_name": delete_url,
                "url_detail_name": detail_url,
                'show_detail_btn': self.show_detail_btn,
                'show_update_btn': self.show_update_btn,
                'show_delete_btn': self.show_delete_btn,
                'app': app_label,
                'model': model_name.replace('_', '-')
            }
        )

    def get_options_template_column(self):
        return 'generics/options.html'

    def get_add_url(self):
        """
        Devuelve la url del botón de registro. Sobreescriba este metódo
        si necesita revolver una url personalizada.
        :return:
        """
        return self.add_url

    # Permite exportar el contenido conmunmente a CSV.
    def get_allow_export(self):
        return self.allow_export

    def get_context_data(self, **kwargs):
        context = super(ListView, self).get_context_data(**kwargs)
        context['title'] = self.get_title()
        context['add_url'] = self.get_add_url()
        context['q'] = self.request.GET.get('q', '')
        context['allow_export'] = self.get_allow_export()

        return context

    def _get_query_fields(self, q):
        if self.search_fields and len(self.search_fields) > 0:
            fields = self.search_fields
        else:
            fields = [f.name for f in self.model._meta.get_fields() if
                      isinstance(f, CharField) or isinstance(f, TextField)]
        queries = None
        for f in fields:
            if queries:
                queries = queries | Q(**{"{0}__icontains".format(f): q})
            else:
                queries = Q(**{"{0}__icontains".format(f): q})
        return queries

    def get_queryset(self):
        query = super(ListView, self).get_queryset()
        q = self.request.GET.get('q', None)
        if q:
            queries = self._get_query_fields(q)
            # for qs in queries:
            query = query.filter(Q(queries))
        return query

    def get(self, request, *args, **kwargs):
        if request.GET.get('export', False):
            return self.get_file()
        else:
            return super(ListView, self).get(request, *args, **kwargs)

    def as_values(self, table, rows, exclude_columns = None):
        """
        Return a row iterator of the data which would be shown in the table where
        the first row is the table headers.

        arguments:
            exclude_columns (iterable): columns to exclude in the data iterator.

        This can be used to output the table data as CSV, excel, for example using the
        `~.export.ExportMixin`.

        If a column is defined using a :ref:`table.render_FOO`, the returned value from
        that method is used. If you want to differentiate between the rendered cell
        and a value, use a `value_Foo`-method::

            class Table(tables.Table):
                name = tables.Column()

                def render_name(self, value):
                    return format_html('<span class="name">{}</span>', value)

                def value_name(self, value):
                    return value

        will have a value wrapped in `<span>` in the rendered HTML, and just returns
        the value when `as_values()` is called.

        Note that any invisible columns will be part of the row iterator.
        """
        from django.utils.encoding import force_str

        if exclude_columns is None:
            exclude_columns = ()

        columns = [
            column
            for column in table.columns.iterall()
            if not (column.column.exclude_from_export or column.name in exclude_columns)
        ]

        yield [force_str(column.header, strings_only = True) for column in columns]

        for row in rows:
            yield [
                force_str(row.get_cell_value(column.name), strings_only = True) for column
                in columns
            ]

    def get_csv_file_name(self):
        import datetime
        dt = datetime.datetime.now()
        modelname = get_model_name(self.model)
        return f'{modelname}_{dt.year}{dt.month}{dt.day}{dt.hour}{dt.minute}{dt.second}'

    def get_file(self):
        import csv
        response = HttpResponse(content_type = 'text/csv')
        filename = self.get_csv_file_name()
        response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'

        writer = csv.writer(response)
        rows = self.as_values(
            self.get_table(),
            self.get_table().paginated_rows
        )
        for row in rows:
            writer.writerow(row)
        return response


class CreateView(PermissionViewMixin, BreadCrumbs, BaseViewMixin, generic.CreateView):
    title = 'Registrar'
    template_name = 'generics/create.html'
    permission_suffix = 'add'

    def get_success_url(self):
        messages.success(self.request, 'Registro almacenado correctamente.')
        return super(CreateView, self).get_success_url()

    def get_context_data(self, **kwargs):
        context = super(CreateView, self).get_context_data(**kwargs)
        context['title'] = self.get_title()
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context


class UpdateView(PermissionViewMixin, BreadCrumbs, BaseViewMixin, generic.UpdateView):
    title = 'Actualizar'
    template_name = 'generics/create.html'
    permission_suffix = 'change'

    def get_success_url(self):
        messages.success(self.request, 'Registro actualizado correctamente.')
        return super(UpdateView, self).get_success_url()

    def get_title(self):
        return f'{self.title} {get_model_title(self.model)} - {self.object}'

    def get_context_data(self, **kwargs):
        context = super(UpdateView, self).get_context_data(**kwargs)
        context['title'] = self.get_title()
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context


class DeleteView(PermissionViewMixin, BreadCrumbs, BaseViewMixin, generic.DeleteView):
    title = 'Eliminar'
    template_name = 'generics/delete.html'
    permission_suffix = 'delete'

    def get_success_url(self):
        messages.success(self.request, 'Registro eliminado correctamente.')
        return super(DeleteView, self).get_success_url()

    def get_title(self):
        return f'{self.title} - {self.object}'

    def get_context_data(self, **kwargs):
        context = super(DeleteView, self).get_context_data(**kwargs)
        context['title'] = self.get_title()
        context['breadcrumbs'] = self.get_breadcrumbs()
        context['objects'] = [self.get_object()]
        return context


class DetailView(PermissionViewMixin, BreadCrumbs, BaseViewMixin, generic.DetailView):
    title = 'Detalle'
    template_name = 'generics/detail.html'
    permission_suffix = 'view'

    def get_context_data(self, **kwargs):
        context = super(DetailView, self).get_context_data(**kwargs)
        context['title'] = self.get_title()
        context['breadcrumbs'] = self.get_breadcrumbs()
        return context
