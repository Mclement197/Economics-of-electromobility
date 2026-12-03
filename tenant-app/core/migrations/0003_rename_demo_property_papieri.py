"""Rename the fictional demo, including its stored invoice display labels.

The user requested Papieri everywhere. Only the known demo's name changes;
issued financial values, line items, bookings, identities and relations remain
untouched. This is not a reseed or a claim that the garage models the real site.
"""
from django.db import migrations


def rename_demo(apps, schema_editor, old, new):
    Property = apps.get_model('core', 'Property')
    Invoice = apps.get_model('core', 'Invoice')
    alias = schema_editor.connection.alias
    properties = Property.objects.using(alias).filter(name=old)
    ids = list(properties.values_list('pk', flat=True))
    Invoice.objects.using(alias).filter(
        household__property_id__in=ids, property_name=old,
    ).update(property_name=new)
    properties.update(name=new)


def forwards(apps, schema_editor):
    rename_demo(apps, schema_editor, 'Lindenhof (demo)', 'Papieri (demo)')


def backwards(apps, schema_editor):
    rename_demo(apps, schema_editor, 'Papieri (demo)', 'Lindenhof (demo)')


class Migration(migrations.Migration):
    dependencies = [('core', '0002_parking_bays_and_floors')]
    operations = [migrations.RunPython(forwards, backwards)]
