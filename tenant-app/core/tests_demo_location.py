"""The demo rename must not reset household or financial records."""
import importlib
import io
from types import SimpleNamespace

from django.apps import apps
from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import Property, Invoice


@override_settings(DEMO_MODE=True)
class DemoLocationTests(TestCase):
    def test_seed_and_existing_data_rename_preserve_records(self):
        call_command('seed_demo', date='2026-11-16T14:30:00+01:00', stdout=io.StringIO())
        demo = Property.objects.get()
        self.assertEqual(demo.name, 'Papieri (demo)')
        self.assertFalse(Invoice.objects.exclude(property_name='Papieri (demo)').exists())
        # Reconstruct the previous deployed fixture and record every core field.
        Property.objects.filter(pk=demo.pk).update(name='Lindenhof (demo)')
        Invoice.objects.update(property_name='Lindenhof (demo)')
        unrelated = Property.objects.create(name='Lindenhof private property')
        snapshot = {model._meta.label: list(model.objects.order_by('pk').values())
                    for model in apps.get_app_config('core').get_models()}
        migration = importlib.import_module('core.migrations.0003_rename_demo_property_papieri')
        editor = SimpleNamespace(connection=SimpleNamespace(alias='default'))
        migration.forwards(apps, editor)
        migration.forwards(apps, editor)  # Safe to repeat.
        for model in apps.get_app_config('core').get_models():
            expected = snapshot[model._meta.label]
            if model is Property:
                for row in expected:
                    if row['id'] == demo.pk:
                        row['name'] = 'Papieri (demo)'
            elif model is Invoice:
                for row in expected:
                    row['property_name'] = 'Papieri (demo)'
            self.assertEqual(list(model.objects.order_by('pk').values()), expected, model._meta.label)
        unrelated.refresh_from_db()
        self.assertEqual(unrelated.name, 'Lindenhof private property')
