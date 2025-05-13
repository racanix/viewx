from django import forms


class GenericForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(GenericForm, self).__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.widgets.Textarea):
                field.widget.attrs.update({'rows': '4', 'cols': '40', 'class': 'form-control'})
                continue
            if not isinstance(field, forms.BooleanField):
                field.widget.attrs.update({'class': 'form-control'})
